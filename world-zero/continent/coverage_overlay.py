"""Overlay authored route proofs over the planning-only continental relief."""
from argparse import ArgumentParser
from html import escape
import json
from pathlib import Path


def render(build,output):
    base=(build/'Continental-Relief.svg').read_text(encoding='utf-8')
    if not base.rstrip().endswith('</svg>'):
        raise ValueError('Expected self-contained continental relief SVG')
    layers=[]
    records=(
        ('Moraine-Seam-Proof.json','Moraine Shelf Seam','#d5f3ff','path','through_walk_steps'),
        ('Lockbank-Freight-Seam-Proof.json','Lockbank Freight','#e8ffb0','route','through_steps'),
        ('Redwash-Quarry-Seam-Proof.json','Redwash Quarry','#ffceb1','route','through_steps'),
    )
    for path,label,color,key,dist in records:
        info=json.loads((build/path).read_text(encoding='utf-8'))
        if not info.get('status','').endswith(('no_install','not_installed')):
            raise ValueError('Coverage overlay requires authored, uninstalled route evidence')
        path_points=info[key]
        if not path_points or type(info[dist]) is not int:
            raise ValueError('Missing route proof')
        xs=[p[0] for p in path_points];zs=[p[2] for p in path_points]
        points=' '.join(f'{x},{z}' for x,_,z in path_points)
        mid=(min(xs)+max(xs))/2
        tag=escape(label)
        layers.append(f'<g><title>{tag}: {info[dist]} exact offline foot steps; not installed</title>'
                      f'<polyline points="{points}" fill="none" stroke="#081e27" stroke-width="38" stroke-linejoin="round"/>'
                      f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="21" stroke-linejoin="round"/>'
                      f'<text x="{mid:g}" y="{max(zs)+108}" text-anchor="middle" fill="{color}"'
                      f' stroke="#071318" stroke-width="8" paint-order="stroke" font-size="64" font-family="sans-serif">{tag}</text></g>')
    note=('<g aria-label="Coverage key"><rect x="1180" y="-2630" rx="25" width="1525" height="324"'
          ' fill="#0c1b22" opacity=".92" stroke="#5d7d82" stroke-width="8"/>'
          '<text x="1235" y="-2535" font-size="76" fill="#fff0cd" font-family="Georgia">Continental reserve</text>'
          '<text x="1235" y="-2462" font-size="54" fill="#e5efda" font-family="sans-serif">Colored areas: planned territory</text>'
          '<text x="1235" y="-2389" font-size="54" fill="#e5efda" font-family="sans-serif">Bright route segments: authored proofs</text>'
          '<text x="1235" y="-2326" font-size="45" fill="#9bb5b5" font-family="sans-serif">No world placement or client validation</text></g>')
    output.write_text(base.rstrip()[:-6]+note+''.join(layers)+'</svg>\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('build',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();render(a.build,a.output)
