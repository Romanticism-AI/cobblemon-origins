import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import java.nio.file.Path;
import java.util.*;
import java.util.zip.ZipFile;
/** Exact official 1.21.1 random-tick and clear-weather native freeze branch audit. */
public class NativeBiomeFreezeBranchAudit{
    static void need(boolean x,String m){if(!x)throw new IllegalStateException(m);}
    static MethodNode method(ZipFile z,String cls,String name,String desc)throws Exception{
        var c=new ClassNode();new ClassReader(z.getInputStream(z.getEntry(cls+".class"))).accept(c,0);
        return c.methods.stream().filter(m->m.name.equals(name)&&m.desc.equals(desc)).findFirst().orElseThrow();
    }
    static int invoke(MethodNode m,String owner,String n,String d){
        var a=m.instructions.toArray();for(int i=0;i<a.length;i++)if(a[i] instanceof MethodInsnNode q&&q.owner.equals(owner)&&q.name.equals(n)&&q.desc.equals(d))return i;throw new IllegalStateException("missing "+owner+"."+n+d);
    }
    static int field(MethodNode m,String owner,String n,String d){
        var a=m.instructions.toArray();for(int i=0;i<a.length;i++)if(a[i] instanceof FieldInsnNode q&&q.owner.equals(owner)&&q.name.equals(n)&&q.desc.equals(d))return i;throw new IllegalStateException("missing "+owner+"."+n);
    }
    public static void main(String[] args)throws Exception{
        try(var z=new ZipFile(Path.of(args[0]).toFile())){
            var caller=method(z,"aqs","t","()V");
            var c=caller.instructions.toArray();
            int random=field(caller,"dcs","o","Ldcs$e;");int call=invoke(caller,"aqu","a","(Ldvi;I)V");
            need(random<call&&c[random+1] instanceof MethodInsnNode n&&n.owner.equals("dcs")&&n.name.equals("c")&&n.desc.equals("(Ldcs$e;)I")&&c[random+2] instanceof VarInsnNode v&&v.getOpcode()==Opcodes.ISTORE&&v.var==10&&c[call-1] instanceof VarInsnNode u&&u.getOpcode()==Opcodes.ILOAD&&u.var==10,"real game-rule getter not used by chunk tick call");
            var tick=method(z,"aqu","a","(Ldvi;I)V");var t=tick.instructions.toArray();int helper=invoke(tick,"aqu","a","(Ljd;)V");
            need(helper==201&&t[183] instanceof VarInsnNode v&&v.var==2&&t[184] instanceof JumpInsnNode j&&j.getOpcode()==Opcodes.IF_ICMPGE&&tick.instructions.indexOf(j.label)>helper,"real iceandsnow loop not controlled by supplied integer");
            need(t[189] instanceof IntInsnNode bound&&bound.operand==48&&t[190] instanceof MethodInsnNode rng&&rng.owner.equals("ayw")&&rng.name.equals("a")&&rng.desc.equals("(I)I"),"native random precipitation sample bound changed");
            var precipitation=method(z,"aqu","a","(Ljd;)V");int freeze=invoke(precipitation,"ddw","a","(Ldcz;Ljd;)Z");int ice=field(precipitation,"dga","dO","Ldfy;");
            int write=invoke(precipitation,"aqu","b","(Ljd;Ldtc;)Z");int rain=invoke(precipitation,"aqu","ad","()Z");
            need(freeze<ice&&ice<write&&write<rain,"cold ice mutation unexpectedly rain-gated");
            var biome=method(z,"ddw","a","(Ldcz;Ljd;Z)Z");
            need(invoke(biome,"ddw","c","(Ljd;)Z")<invoke(biome,"dcz","b_","(Ljd;)Lepe;"),"native cold eligibility or fluid check differs");
            // Bootstrap exact native identities, not strings inferred from mappings.
            Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
            var rule=Class.forName("dcs").getField("o").get(null);
            need(Class.forName("dcs$e").getMethod("a").invoke(rule).equals("randomTickSpeed"),"native rule identity differs");
            need(Class.forName("dga").getField("dO").get(null).toString().equals("Block{minecraft:ice}"),"native ice singleton identity differs");
            System.out.println("PASS official randomTickSpeed getter→native tickChunk→iceandsnow random48→cold freeze→actual ICE before rain predicate; no level boot");
        }
    }
}
