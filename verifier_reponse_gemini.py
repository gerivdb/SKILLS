import asyncio
import websockets
import json

WS_URL = "ws://127.0.0.1:9222/devtools/page/ABC52FDEBAB06516AB4AA4BD6F43A90B"

async def send_and_wait(ws, cmd_dict, timeout=10):
    cmd_id = cmd_dict["id"]
    await ws.send(json.dumps(cmd_dict))
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        remaining = deadline - asyncio.get_event_loop().time()
        if remaining <= 0:
            raise TimeoutError(f"Timeout waiting for id {cmd_id}")
        try:
            resp = json.loads(await asyncio.wait_for(ws.recv(), timeout=remaining))
        except asyncio.TimeoutError:
            raise TimeoutError(f"Timeout waiting for id {cmd_id}")
        if resp.get("id") == cmd_id:
            return resp

async def main():
    async with websockets.connect(WS_URL, open_timeout=15) as ws:
        await send_and_wait(ws, {"id": 1, "method": "Runtime.enable"})
        
        await asyncio.sleep(8)
        
        js = """
        (function(){
            const els = document.querySelectorAll('div.response-content, div.markdown.markdown-main-panel, [class*="f9bf"]');
            const results = [];
            els.forEach((el, i) => {
                results.push({index: i, text: el.textContent ? el.textContent.trim().substring(0, 500) : '', class: el.className});
            });
            return results;
        })()
        """
        resp = await send_and_wait(ws, {"id": 2, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}})
        result = resp.get("result", {}).get("result", {}).get("value", [])
        print(f"Elements trouves: {len(result)}")
        for r in result[:5]:
            print(f"  [{r.get('index')}] class={r.get('class')}: {r.get('text', '')[:200]}...")

asyncio.run(main())
