"""Persistence for uploads and sessions.

* GitHubStore: when st.secrets has GITHUB_TOKEN and DATA_REPO, files and the
  metadata JSON live on the repo's `data` branch (via the GitHub contents API),
  because Streamlit Community Cloud's disk is wiped on every restart.
* LocalStore: otherwise everything goes to ./local_store (git-ignored).
"""
import base64, json, os, time
import requests

META_PATH = "store/meta.json"
EMPTY = {"uploads": [], "sessions": []}


class StoreError(RuntimeError):
    pass


class LocalStore:
    kind = "local"

    def __init__(self, root):
        self.root = root
        os.makedirs(os.path.join(root, "store", "files"), exist_ok=True)

    def _p(self, path):
        return os.path.join(self.root, path)

    def read_meta(self):
        p = self._p(META_PATH)
        if not os.path.exists(p):
            return json.loads(json.dumps(EMPTY))
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def update_meta(self, mutate, message="update"):
        meta = self.read_meta()
        mutate(meta)
        tmp = self._p(META_PATH) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1, ensure_ascii=False)
        os.replace(tmp, self._p(META_PATH))
        return meta

    def put_file(self, path, data, message="upload"):
        p = self._p(path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)

    def get_file(self, path):
        with open(self._p(path), "rb") as f:
            return f.read()

    def delete_file(self, path, message="delete"):
        try:
            os.remove(self._p(path))
        except FileNotFoundError:
            pass


class GitHubStore:
    kind = "github"
    API = "https://api.github.com"

    def __init__(self, token, repo, branch="data"):
        self.repo, self.branch = repo, branch
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                               "X-GitHub-Api-Version": "2022-11-28"})

    def _url(self, path):
        return f"{self.API}/repos/{self.repo}/contents/{path}"

    def _get_json(self, path):
        r = self.s.get(self._url(path), params={"ref": self.branch}, timeout=30)
        if r.status_code == 404:
            return None, None
        if r.status_code != 200:
            raise StoreError(f"GitHub read failed ({r.status_code}): {r.text[:200]}")
        j = r.json()
        raw = base64.b64decode(j.get("content") or "") if j.get("content") else self.get_file(path)
        return json.loads(raw.decode("utf-8")), j["sha"]

    def read_meta(self):
        meta, _ = self._get_json(META_PATH)
        return meta or json.loads(json.dumps(EMPTY))

    def _put(self, path, data, message, sha=None):
        body = {"message": message, "content": base64.b64encode(data).decode(), "branch": self.branch}
        if sha:
            body["sha"] = sha
        return self.s.put(self._url(path), json=body, timeout=120)

    def update_meta(self, mutate, message="update"):
        for attempt in range(4):  # optimistic concurrency: retry if someone else wrote first
            meta, sha = self._get_json(META_PATH)
            meta = meta or json.loads(json.dumps(EMPTY))
            mutate(meta)
            r = self._put(META_PATH, json.dumps(meta, indent=1, ensure_ascii=False).encode("utf-8"), message, sha)
            if r.status_code in (200, 201):
                return meta
            if r.status_code in (409, 422):
                time.sleep(0.6 * (attempt + 1))
                continue
            raise StoreError(f"GitHub write failed ({r.status_code}): {r.text[:200]}")
        raise StoreError("GitHub write kept conflicting; please try again.")

    def put_file(self, path, data, message="upload"):
        r = self._put(path, data, message)
        if r.status_code not in (200, 201):
            raise StoreError(f"GitHub upload failed ({r.status_code}): {r.text[:200]}")

    def get_file(self, path):
        r = self.s.get(self._url(path), params={"ref": self.branch},
                       headers={"Accept": "application/vnd.github.raw"}, timeout=120)
        if r.status_code != 200:
            raise StoreError(f"GitHub download failed ({r.status_code})")
        return r.content

    def delete_file(self, path, message="delete"):
        r = self.s.get(self._url(path), params={"ref": self.branch}, timeout=30)
        if r.status_code != 200:
            return
        self.s.delete(self._url(path), json={"message": message, "sha": r.json()["sha"], "branch": self.branch}, timeout=30)
