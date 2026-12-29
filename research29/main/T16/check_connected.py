"""Verify the five T16 seed families and their connected support."""
import os
from pathlib import Path
import subprocess
import tempfile
import zlib

from verify import HERE, components, labels, require


def decompress(path):
    decoder = zlib.decompressobj()
    data = decoder.decompress(path.read_bytes())
    require(decoder.eof and not decoder.unused_data)
    return data


def main():
    labels()
    keys = [str(n)+''.join(map(str, r))
            for n in (637, 638, 639) for r in sorted(components(n))]
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(folder) / 'check_connected'
        subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++17', '-O3',
                        '-Wall', '-Wextra', str(HERE/'check_connected.cpp'),
                        '-o', str(exe)], check=True)
        with subprocess.Popen([str(exe)], stdin=subprocess.PIPE) as proc:
            try:
                for key in keys:
                    for t in range(5):
                        where = HERE/'link'/str(t) if t else HERE
                        data = decompress(where/(key+'.z'))
                        if t == 0:
                            size = len(data)
                        require(len(data) == size)
                        proc.stdin.write(data)
            finally:
                proc.stdin.close()
            if proc.wait():
                raise SystemExit('T16 verification failed')


if __name__ == '__main__':
    main()
