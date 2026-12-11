"""Download and verify the public UCI workbook used in the recorded analysis."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def fetch():
    manifest = json.loads((ROOT / 'data/source_manifest.json').read_text())
    target = ROOT / 'data/raw' / manifest['file_name']
    expected = manifest['sha256']
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() != expected:
            raise ValueError('The existing workbook differs from the recorded source. '
                             'Move it to a separate path before downloading this snapshot.')
        print(f'Verified existing source: {target.name}')
        return target

    with urlopen(manifest['source_url'], timeout=60) as response:
        archive_bytes = response.read()
    if sha256(archive_bytes).hexdigest() != manifest['archive_sha256']:
        raise ValueError('The UCI archive has changed. Review its provenance before using it.')
    with ZipFile(BytesIO(archive_bytes)) as archive:
        workbook = archive.read(manifest['file_name'])
    if sha256(workbook).hexdigest() != expected:
        raise ValueError('The workbook does not match the recorded source checksum.')

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(workbook)
        temporary.replace(target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f'Downloaded and verified {target.name}: {len(workbook):,} bytes')
    return target


if __name__ == '__main__':
    fetch()
