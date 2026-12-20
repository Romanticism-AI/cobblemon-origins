"""Strict Java 21 F001/F003/F008/F009/F014/F015/F016/F018/F019/F020/F021/F022/F023/F024/F025/F026/F027/F029/F004/F002/F010/F011/F012/F013/F028/F033/F075 rehearsals with exact catalog."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
from audit_root_policy import PINS
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--java',default='java');a=p.parse_args()
    raw=a.catalog.read_bytes()
    if sha256(raw).hexdigest()!=PINS['catalog']:p.error('unreviewed Stage II catalog')
    rows=json.loads(raw)['registry']
    data=''.join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode('ascii')
    if sha256(data).hexdigest()!=PINS['manifest']:p.error('unreviewed root manifest')
    with TemporaryDirectory(prefix='origins-pidgey-keen-') as d:
        root=Path(d);manifest=root/'roots.tsv';manifest.write_bytes(data)
        run([a.java,'-m','jdk.compiler/com.sun.tools.javac.Main','-Werror','-Xlint:all','-proc:none','-source','21','-target','21','-d',d,
             *[str(HERE/(n+'.java')) for n in ('RootBondPolicy','PidgeyKeenEye','PidgeyKeenEyeTest','IgglybuffSing','IgglybuffSingTest','HoothootDreamEater','HoothootDreamEaterTest','SwinubScentMark','SwinubScentMarkTest','HoundourDuskPen','HoundourDuskPenTest','AronIronBrace','AronIronBraceTest','FrillishHex','FrillishHexTest','ChinglingHelpingHand','ChinglingHelpingHandTest','CleffaCuteCharm','CleffaCuteCharmTest','GeodudeSturdy','GeodudeSturdyTest','MagikarpDesperateFighter','MagikarpDesperateFighterTest','BuizelTidePursuit','BuizelTidePursuitTest','BergmiteGlacialRecovery','BergmiteGlacialRecoveryTest','LitwickWicklight','LitwickWicklightTest','MisdreavusAstonish','MisdreavusAstonishTest','OshawottShellDuel','OshawottShellDuelTest','RaltsEmpathicWard','RaltsEmpathicWardTest','RuffletSkywardChallenge','RuffletSkywardChallengeTest','SeelDivingRescue','SeelDivingRescueTest','ShellderSpikeVolley','ShellderSpikeVolleyTest','SneaselKeenEye','SneaselKeenEyeTest','SnomSilkLine','SnomSilkLineTest','SnoruntSnowHollow','SnoruntSnowHollowTest','SphealPackShelter','SphealPackShelterTest','SquirtleTorrent','SquirtleTorrentTest','StarlyFlockRhythm','StarlyFlockRhythmTest','TogepiWish','TogepiWishTest')]],check=True,timeout=30)
        for name in ('PidgeyKeenEyeTest','IgglybuffSingTest','HoothootDreamEaterTest','SwinubScentMarkTest','HoundourDuskPenTest','AronIronBraceTest','FrillishHexTest','ChinglingHelpingHandTest','CleffaCuteCharmTest','GeodudeSturdyTest','MagikarpDesperateFighterTest','BuizelTidePursuitTest','BergmiteGlacialRecoveryTest','LitwickWicklightTest','MisdreavusAstonishTest','OshawottShellDuelTest','RaltsEmpathicWardTest','RuffletSkywardChallengeTest','SeelDivingRescueTest','ShellderSpikeVolleyTest','SneaselKeenEyeTest','SnomSilkLineTest','SnoruntSnowHollowTest','SphealPackShelterTest','SquirtleTorrentTest','StarlyFlockRhythmTest','TogepiWishTest'):
            run([a.java,'-cp',d,'origins.partybond.root.'+name,str(manifest),str(a.catalog.resolve())],check=True,timeout=20)
