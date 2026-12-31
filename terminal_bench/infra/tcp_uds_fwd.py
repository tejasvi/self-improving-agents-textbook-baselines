"""Forward TCP HOST:PORT to the flagship proxy's Unix socket, so SWE-bench task containers on the docker bridge
reach the proxy at http://172.17.0.1:8080 (same relay as infra/sbx_fwd.py, with a bind address argument)."""
import asyncio, sys
HOST = sys.argv[1]; PORT = int(sys.argv[2]); SOCK = sys.argv[3]
async def pipe(r, w):
    try:
        while True:
            b = await r.read(65536)
            if not b: break
            w.write(b); await w.drain()
    except Exception: pass
    finally:
        try: w.close()
        except Exception: pass
async def handle(cr, cw):
    try: ur, uw = await asyncio.open_unix_connection(SOCK)
    except Exception:
        cw.close(); return
    await asyncio.gather(pipe(cr, uw), pipe(ur, cw))
async def main():
    srv = await asyncio.start_server(handle, HOST, PORT)
    async with srv: await srv.serve_forever()
asyncio.run(main())
