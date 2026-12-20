import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipOutputStream;
import net.fabricmc.loader.impl.lib.classtweaker.api.ClassTweaker;
import net.fabricmc.loader.impl.lib.classtweaker.api.ClassTweakerReader;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.ClassNode;

/** Exact shipped Cobblemon access changes, class bytes only; no game or mod bootstrap. */
final class FrostpineOfflineAccess {
    public static void main(String[] argv)throws Exception{
        if(argv.length!=3)throw new IllegalArgumentException("official intermediary, Cobblemon, temp artifact");
        try(var runtime=new ZipFile(argv[0]);var cobblemon=new ZipFile(argv[1]);
            var overlay=new ZipOutputStream(Files.newOutputStream(Path.of(argv[2])))){
            var tweak=ClassTweaker.newInstance();
            try(var stream=cobblemon.getInputStream(cobblemon.getEntry("cobblemon-common.accesswidener"))){
                ClassTweakerReader.create(tweak).read(stream.readAllBytes(),"intermediary");
            }
            boolean exact=false;
            int emitted=0;
            for(String name:tweak.getTargets().stream().sorted().toList()){
                String path=name.replace('.','/')+".class";
                if(!path.startsWith("net/minecraft/"))continue;
                var entry=runtime.getEntry(path);
                if(entry==null)continue; // includes client-only targets
                try(var bytes=runtime.getInputStream(entry)){
                    var read=new ClassReader(bytes);
                    var out=new ClassWriter(0);
                    read.accept(tweak.createClassVisitor(Opcodes.ASM9,out,(generated,ignored)->{
                        throw new AssertionError("unexpected generated classes from access descriptor");
                    }),0);
                    byte[] after=out.toByteArray();
                    if(path.equals("net/minecraft/class_1309.class")){
                        var original=new ClassNode();read.accept(original,ClassReader.SKIP_CODE);
                        var changed=new ClassNode();new ClassReader(after).accept(changed,ClassReader.SKIP_CODE);
                        exact=original.methods.stream().anyMatch(m->m.name.equals("method_18377")&&(m.access&Opcodes.ACC_FINAL)!=0)
                            &&changed.methods.stream().anyMatch(m->m.name.equals("method_18377")&&(m.access&Opcodes.ACC_FINAL)==0);
                    }
                    var member=new ZipEntry(path);member.setTime(315532800000L);overlay.putNextEntry(member);
                    overlay.write(after);overlay.closeEntry();emitted++;
                }
            }
            if(!exact)throw new AssertionError("exact release Cobblemon extends the native method after declared access widening");
            System.out.println("applied release Cobblemon accessor to "+emitted+" official native classes offline; no game boot");
        }
    }
}
