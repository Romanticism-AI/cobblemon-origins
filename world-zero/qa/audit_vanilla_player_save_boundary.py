"""Check the exact Mojang 1.21.1 loot-redemption save boundary without opening player data."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from subprocess import check_output
from tempfile import TemporaryDirectory
from zipfile import ZipFile

OFFICIAL='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
INNER='c301de10f575027d13eac18c7f34409d60648cf56a35d566aa1f530ff617840a'
MAPPINGS='9d0b04bead421c8229aff14b534432bbc927bea642e7c8593d1276b8df8ba53f'
MEMBER='META-INF/versions/1.21.1/server-1.21.1.jar'
# Names independently recovered from the official 1.21.1 Mojang server mappings.
CLASSES=('eri','ad','ad$5','uo') # PlayerDataStorage, Util, Util move supplier, NbtIo


def method(body, signature):
    lines=body.splitlines()
    starts=[i for i,line in enumerate(lines) if line.strip()==signature]
    if len(starts)!=1:
        raise ValueError(f'absent or ambiguous native member: {signature}')
    start=starts[0]
    end=next((j for j in range(start+1,len(lines)) if lines[j].startswith('  ') and
              not lines[j].startswith('   ') and lines[j].endswith(';')),len(lines))
    return '\n'.join(lines[start:end])


def ordered(body, terms):
    index=-1
    for term in terms:
        index=body.find(term,index+1)
        if index<0:
            raise ValueError(f'native sequence no longer proves {term}')


def inspect(bytecode):
    save=method(bytecode['eri'],'public void a(cmx);')
    gwrite=method(bytecode['uo'],'public static void a(ub, java.nio.file.Path) throws java.io.IOException;')
    replace=method(bytecode['ad'],'public static void a(java.nio.file.Path, java.nio.file.Path, java.nio.file.Path);')
    operation=method(bytecode['ad'],'public static boolean a(java.nio.file.Path, java.nio.file.Path, java.nio.file.Path, boolean);')
    rename=method(bytecode['ad$5'],'public boolean getAsBoolean();')
    load=method(bytecode['eri'],'public java.util.Optional<ub> b(cmx);')
    ordered(save,('cmx.f:','Files.createTempFile:','uo.a:(Lub;Ljava/nio/file/Path;)V',
                  'ad.a:(Ljava/nio/file/Path;Ljava/nio/file/Path;Ljava/nio/file/Path;)V',
                  'Failed to save player data','Class java/lang/Exception'))
    ordered(replace,('Path;Z)Z','pop','return'))
    ordered(gwrite,('Field a:[Ljava/nio/file/OpenOption;','Files.newOutputStream:','BufferedOutputStream','OutputStream.close:'))
    ordered(bytecode['uo'].rsplit('  static {};',1)[-1],
            ('StandardOpenOption.SYNC','StandardOpenOption.WRITE','StandardOpenOption.CREATE',
             'StandardOpenOption.TRUNCATE_EXISTING','Field a:[Ljava/nio/file/OpenOption;'))
    # The three-argument wrapper discards success; replacement is an ordered
    # sequence of supplier operations, not one exposed recoverable commit.
    if operation.count('a:(Ljava/nio/file/Path;Ljava/nio/file/Path;)Ljava/util/function/BooleanSupplier;')<3:
        raise ValueError('native replacement stages changed')
    ordered(rename,('iconst_0','anewarray','java/nio/file/CopyOption','Files.move:','Failed to rename'))
    if any(term in text for term in ('StandardCopyOption.ATOMIC_MOVE','FileChannel.force:')
           for text in (save,operation,rename)):
        raise ValueError('native move/durability changed; review before reusing conclusion')
    ordered(load,('String .dat','Optional.isEmpty:','Optional.or:'))
    if 'String .dat_old' not in bytecode['eri']:
        raise ValueError('native previous-save fallback changed')
    return {'saved_payload_is_sync_requested_temp_file':True,
            'stock_save_return_carries_commit_success':False,
            'stock_rename_explicit_atomic_option':False,
            'stock_replace_has_multiple_operations':True,
            'native_load_can_fall_back_to_previous_save':True,
            'transactional_inventory_marker_proven':False,
            'accept_stock_save_return_as_redemption_receipt':False}


def audit(server_jar,javap):
    payload=server_jar.read_bytes()
    if sha256(payload).hexdigest()!=OFFICIAL:
        raise ValueError('expected exact official Minecraft Java 1.21.1 server')
    with ZipFile(BytesIO(payload)) as z:
        core=z.read(MEMBER)
    if sha256(core).hexdigest()!=INNER:
        raise ValueError('unexpected exact Mojang inner server bytes')
    with TemporaryDirectory(prefix='origins-player-save-abi-') as workspace:
        jar=Path(workspace)/'server-inner.jar'
        jar.write_bytes(core)
        methods={}
        for name in CLASSES:
            data=check_output([javap,'-p','-c','-classpath',str(jar),name],text=True,timeout=25)
            if not re.search(r'\bclass '+re.escape(name)+r'\b',data):
                raise ValueError(f'javap did not inspect the requested class {name}')
            methods[name]=data
        return {'schema':'origins/vanilla-player-save-boundary/1',
                'official_server_sha256':OFFICIAL,'inner_server_sha256':INNER,
                'official_mappings_sha256':MAPPINGS,'stock_only':True,'server_started':False,
                'player_save_read_or_written':False,**inspect(methods)}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('server_jar',type=Path)
    p.add_argument('--javap',default='javap')
    a=p.parse_args()
    print(json.dumps(audit(a.server_jar,a.javap),indent=2,sort_keys=True))
