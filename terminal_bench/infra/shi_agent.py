"""Harbor adapter: runs an unmodified DGM-style agent (seed / cap16k / L / redesign / evolved) inside a task container.
Same for every arm: portable Python at /opt/shi, git installed if missing, a throw-away git repository in the task's
working directory when there is none (the agents expect one), removed again before grading."""
import json, os, sys, shlex
from pathlib import Path
sys.path.insert(0, os.path.expanduser('~/pilot/infra'))
from harbor.agents.installed.base import BaseInstalledAgent
from llm_proxy_tb import make_token, SECRET_PATH
P = Path(os.path.expanduser('~/pilot'))
BUDGET = {'claude-opus-5-6': 2.0, 'claude-sonnet-5-6': 1.0, 'gemini-4-neon': 1.0, 'gemini-helium': 1.0, 'claude-haiku-5-5': 0.25}

PREP = r'''set -u
cd "$WD"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git init -q . && touch /opt/shi_run/made_git
  find . -path ./.git -prune -o -type f -size +1M -print 2>/dev/null | sed 's|^\./|/|' > .git/info/exclude
  timeout 90 git add -A >/dev/null 2>&1; rm -f .git/index.lock
fi
git -c user.name=agent -c user.email=agent@local rev-parse HEAD >/dev/null 2>&1 || \
  git -c user.name=agent -c user.email=agent@local commit -q --allow-empty -m base >/dev/null 2>&1
git rev-parse HEAD > /opt/shi_run/base
'''
RUN = r'''cd /opt/shi_run/agent
PS=$(cat /opt/shi_run/instruction.txt)
setsid /opt/shi/python/bin/python3 coding_agent.py --problem_statement "$PS" --git_dir "$WD" --base_commit "$(cat /opt/shi_run/base)" \
  --chat_history_file /logs/agent/chat.md --outdir /opt/shi_run --language python > /logs/agent/stdout.txt 2> /logs/agent/stderr.txt &
p=$!; echo $p > /opt/shi_run/pid; wait $p; echo $? > /logs/agent/rc.txt; exit 0
'''
CLEAN = r'''[ -s /opt/shi_run/pid ] && kill -9 "$(cat /opt/shi_run/pid)" 2>/dev/null
if [ -e /opt/shi_run/made_git ] && [ -d "$WD/.git" ]; then rm -rf -- "$WD/.git"; fi
rm -rf -- /opt/shi_run; true
'''

class ShiAgent(BaseInstalledAgent):
    def __init__(self, logs_dir, *a, arm='seed', **kw):
        self.arm = arm
        super().__init__(logs_dir, *a, **kw)
    @staticmethod
    def name(): return 'shi'
    def version(self): return self.arm
    def get_version_command(self): return None
    def _model(self): return self.model_name.split('/')[-1]
    async def install(self, env):
        await self.ensure_system_dependencies(env, ('bash', 'git', 'tar'))
        await self.exec_as_root(env, 'mkdir -p /opt/shi /opt/shi_run/agent /logs/agent')
        await env.upload_file(P / 'shi_python.tar.gz', '/opt/shi/py.tgz')
        await self.exec_as_root(env, 'tar -xzf /opt/shi/py.tgz -C /opt/shi && rm /opt/shi/py.tgz && /opt/shi/python/bin/python3 -c "import anthropic, openai, backoff, git"')
        await env.upload_dir(P / 'agents' / self.arm, '/opt/shi_run/agent')
    async def run(self, instruction, environment, context):
        run_id = f'{self.logs_dir.parent.parent.name}/{self.logs_dir.parent.name}'
        m = self._model()
        tok = make_token(dict(run=run_id, model=m, budget_usd=BUDGET[m], single_tool_call=True), open(SECRET_PATH, 'rb').read())
        f = self.logs_dir / 'instruction.txt'; f.write_text(instruction)
        await environment.upload_file(f, '/opt/shi_run/instruction.txt')
        wd = (await environment.exec('pwd')).stdout.strip().splitlines()[-1]
        (self.logs_dir / 'shi_meta.json').write_text(json.dumps({'arm': self.arm, 'model': m, 'run': run_id, 'wd': wd}))
        e = {'WD': wd}
        try:
            await environment.exec(PREP, env=e, user='root')
            await environment.exec(RUN, env={**e, 'ANTHROPIC_BASE_URL': 'http://172.17.0.1:8080', 'ANTHROPIC_API_KEY': tok}, user='root')
        finally:
            await environment.exec(CLEAN, env=e, user='root')
    def populate_context_post_run(self, context): pass
