"""Install the exact browser runtime used by the published learning studio."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import tarfile

VERSION = "0.27.7"
NPM_SHA = "89d5d952675eb08e11286e52c7238f1248ce71726e896db9703e73bef23dc343"
SQLITE_SHA = "43061928762b03482676a1e11dcef99a003148e59fe914b6a3e41180c382cfc3"
SQLITE = "sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl"
FILES = ("README.md", "package.json", "pyodide.js", "pyodide.mjs",
         "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json")


def download(url, expected):
    with urlopen(url, timeout=90) as response:
        data = response.read()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {url}")
    return data


def install():
    destination = Path(__file__).resolve().parents[1] / "runtime"
    archive = download(f"https://registry.npmjs.org/pyodide/-/pyodide-{VERSION}.tgz", NPM_SHA)
    sqlite = download(f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/{SQLITE}", SQLITE_SHA)
    destination.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp)
        with tarfile.open(fileobj=BytesIO(archive), mode="r:gz") as package:
            for name in FILES:
                member = package.getmember("package/" + name)
                if not member.isfile():
                    raise ValueError(f"Expected a file for {name}")
                (staging / name).write_bytes(package.extractfile(member).read())
        (staging / SQLITE).write_bytes(sqlite)
        for item in staging.iterdir():
            item.replace(destination / item.name)
    print(f"Installed Pyodide {VERSION} and SQLite in {destination}")


if __name__ == "__main__":
    install()
