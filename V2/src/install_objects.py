"""Localise only freshly-written ST12 files into 04_Blender on success."""
from portable import *
P=D['04'];temp=TEMP/'standalone'
which=sys.argv[1:]or['inventory']
catalogs={tag:json.loads((P/(tag+'.json')).read_text())for tag in which}
meta={k:v for book in catalogs.values()for k,v in book.items()}
for z in meta.values():
    path=temp/z['file'];assert path.is_file()
for k,z in meta.items():
    p=temp/z['file'];pack(p)
    shutil.copyfile(p,P/z['file'])
    z['bytes']=p.stat().st_size
for tag,book in catalogs.items():savej(P/(tag+'.json'),book)
print('DESKTOP',len(meta))
