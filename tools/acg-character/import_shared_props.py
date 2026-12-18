"""Import only mapped handheld try-on GLBs, outside the character assets."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

source = Path('G:/我的雲端硬碟/project/cosmos_chimera_forge/procedural_gear_tryon/action_tools_supplement')
dest = Path(__file__).resolve().parents[2]/'Art/_incoming/astraArt18/fitting/props'


def build():
    dest.mkdir(exist_ok=True)
    archive = source/'action_tools_supplement_20_all.zip'
    with ZipFile(archive) as z:
        mapping = json.loads(z.read('action_tools_mapping.json'))
        if mapping != json.loads((source/'action_tools_mapping.json').read_bytes()):
            raise ValueError('Drive package differs from current mapping')
        tools = []
        for item in mapping['tools']:
            if item['socket'] not in ('Socket_HandL_Prop','Socket_HandR_Prop'):
                continue
            file = item['glb']
            if Path(file).name != file or file != 'tryon_action_'+item['tool_id']+'.glb':
                raise ValueError(file)
            blob = z.read('glb/'+file)
            if blob[:4] != b'glTF' or len(blob) != item['bytes']:
                raise ValueError(file)
            (dest/file).write_bytes(blob)
            tools.append(dict(item,sha256=hashlib.sha256(blob).hexdigest()))
        print([t['name_zh'] for t in tools])
        (dest/'tools.json').write_text(json.dumps(dict(tools=tools,
            archive=archive.name,sha256=hashlib.sha256(archive.read_bytes()).hexdigest()),
            ensure_ascii=False,indent=2),encoding='utf8')


if __name__ == '__main__':
    build()
