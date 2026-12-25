import json, subprocess, time, os
seen = ""
end = time.time() + 20500
while time.time() < end:
    subprocess.run(["git", "fetch", "-q", "origin"])
    subprocess.run(["git", "reset", "-q", "--hard", "origin/main"])
    if os.path.exists("cmd.json"):
        try:
            c = json.load(open("cmd.json"))
        except Exception:
            c = {}
        cid = str(c.get("id", ""))
        if cid and cid != seen:
            items = c.get("items") or [c]
            res = []
            for it in items:
                args = ["curl", "-sS", "-m", "25", "-o", "resp.body", "-w", "%{http_code}", "-X", it.get("method", "POST"), it["url"]]
                for k, v in (it.get("headers") or {}).items():
                    args += ["-H", "%s: %s" % (k, v)]
                if it.get("body") is not None:
                    args += ["--data-binary", it["body"]]
                r = subprocess.run(args, capture_output=True, text=True)
                try:
                    body = open("resp.body", "rb").read()[:30000].decode("utf-8", "replace")
                except Exception:
                    body = ""
                res.append({"code": r.stdout.strip(), "err": r.stderr[-200:], "body": body})
            seen = cid
            open("resp.json", "w").write(json.dumps({"id": cid, "results": res}))
            subprocess.run(["git", "add", "-f", "resp.json"])
            subprocess.run(["git", "commit", "-q", "-m", "r " + cid])
            p = subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], capture_output=True, text=True)
            if p.returncode != 0:
                subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])
                subprocess.run(["git", "push", "-q", "origin", "HEAD:main"])
    time.sleep(3)
