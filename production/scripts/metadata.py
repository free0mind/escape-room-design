"""Drop Blender's path/time comment segments from the project's JPEG renders.
This touches no compressed pixels, artwork or other metadata.
"""
from plan import DEPT,BUILD
def omit_file_stamp(data):
    assert data[:2]==b'\xff\xd8'
    i=2;out=bytearray(data[:i])
    while i<len(data):
        assert data[i]==255
        tag=data[i+1]
        if tag in (218,217):
            out+=data[i:]
            assert out[-(len(data)-i):]==data[i:]
            break
        size=int.from_bytes(data[i+2:i+4],'big')
        assert size>=2
        end=i+size+2
        if tag!=254 or not data[i+4:end].startswith(b'Blender:'):
            out+=data[i:end]
        i=end
    assert b'Blender:File:' not in out
    return out
def clearp():
    paths=[*DEPT['04'].joinpath('场景图').glob('*.jpg'),*DEPT['09'].glob('*.jpg'),
        *(BUILD/'pano').glob('*.jpg'),*(BUILD/'matchDark').glob('*.jpg'),
        *(BUILD/'inserts'/f'{i:04d}.jpg' for i in (122,218,380))]
    count=0
    for f in paths:
        if not f.is_file():continue
        buf=f.read_bytes()
        stamp=omit_file_stamp(buf)
        if stamp!=buf:
            f.write_bytes(stamp);count+=1
    print('Cleared Blender render comments',count)
if __name__=='__main__':clearp()
