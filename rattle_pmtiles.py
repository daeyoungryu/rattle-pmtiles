"""Batch Hilbert tile IDs for PMTiles v3 coordinates."""
import subprocess
from pathlib import Path


def _execute(payload):
    binary = Path(__file__).with_name('_rattle_pmtiles_data') / 'worker'
    if not binary.is_file():
        raise RuntimeError('Build and install the package before using the worker')
    reply = subprocess.run([str(binary)], input=payload, capture_output=True, timeout=60)
    if reply.returncode == 2:
        raise ValueError('Input violates the worker contract')
    if reply.returncode:
        raise RuntimeError(f'Worker failed with exit status {reply.returncode}')
    return reply.stdout

from array import array
import sys


def tile_ids(tiles):
    '''Return PMTiles v3 tile IDs, retaining input order.'''
    if type(tiles) not in (tuple, list) or len(tiles) > 250000:
        raise ValueError('Expected at most 250,000 triples')
    if not tiles:
        return []
    if array('I').itemsize != 4 or array('Q').itemsize != 8 or sys.byteorder != 'little':
        raise RuntimeError('Requires little-endian 32/64-bit integer arrays')
    data = array('I')
    push = data.append
    for z, x, y in tiles:
        if type(z) is not int or type(x) is not int or type(y) is not int:
            raise ValueError('Expected integer tile coordinates')
        if not 0 <= z <= 31 or min(x, y) < 0 or max(x, y) >= 1 << z:
            raise ValueError('Tile coordinate outside zoom bounds')
        push(z)
        push(x)
        push(y)
    out = _execute(memoryview(data).cast('B'))
    if len(out) != 8 * len(tiles):
        raise RuntimeError('Unexpected number of IDs')
    return array('Q', out).tolist()
