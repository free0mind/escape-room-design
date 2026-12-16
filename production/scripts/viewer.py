"""Build the self-contained orbit viewer; static proof cards are available alongside it."""
from plan import *
import json,base64
def main():
    source=BASE/'production/design/viewer.html';folder=BUILD/'mesh'
    html=source.read_text().replace('__VIEWPORT__',(source.parent/'viewport.js').read_text())
    names={'CAST':'演员与造型',**{k:k+' '+v[0] for k,v in rooms.items() if k!='K'}}
    for k,v in [('OBJECTS',str(json.loads((BUILD/'assembly.json').read_text())['objects'])),('SCENE',json.dumps(json.loads((folder/'manifest.json').read_text()),ensure_ascii=False,separators=(',',':'))),('ROOMS',json.dumps(names,ensure_ascii=False)),('PAYLOAD',base64.b64encode((folder/'data.gz').read_bytes()).decode('ascii'))]:
        assert '__'+k+'__' in html;html=html.replace('__'+k+'__',v)
    (DEPT['04']/'三维图鉴.html').write_text(html)
if __name__=='__main__':main()
