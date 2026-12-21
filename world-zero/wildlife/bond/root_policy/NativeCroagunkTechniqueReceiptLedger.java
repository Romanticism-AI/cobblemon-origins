package origins.partybond.root;
import java.io.IOException;
import java.util.HashSet;
import java.util.IdentityHashMap;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeCroagunkPressureVent.*;

/** OFF exact synchronous original native technique receipt handoff to same player's Pressure observer. */
final class NativeCroagunkTechniqueReceiptLedger{
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;
    private final IdentityHashMap<Object,Boolean> actions=new IdentityHashMap<>(),fields=new IdentityHashMap<>();
    private final HashSet<NativeWildDamageEvidence.FieldKey> keys=new HashSet<>();
    private Scope activeScope;private Prior active;private boolean retired;
    private NativeCroagunkTechniqueReceiptLedger(MinecraftServer s,class_3218 w,class_3222 p){server=s;world=w;warrior=p;}
    static NativeCroagunkTechniqueReceiptLedger candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p)throws IOException{
        if(!enabled)return new NativeCroagunkTechniqueReceiptLedger(null,null,null);
        if(s==null||w==null||p==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)throw new IOException("missing private F039 technique receipt scope");
        return new NativeCroagunkTechniqueReceiptLedger(s,w,p);
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&warrior==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world&&warrior.method_5805()
        &&!warrior.method_31481()&&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    CroagunkPressureVent.Result deliver(NativeCroagunkPressureVent observer,Scope scope,Prior proof,int t){
        if(!live(t)||active!=null||observer==null||!observer.boundTo(server,world,warrior)||scope==null||!scope.valid()||proof==null
            ||!proof.valid(warrior,world,proof.originalOperation(),t)||!proof.target().method_5805()||actions.size()>=65536
            ||actions.containsKey(proof.originalOperation())||fields.containsKey(proof.field())||keys.contains(proof.field().fieldKey()))return null;
        actions.put(proof.originalOperation(),Boolean.TRUE);fields.put(proof.field(),Boolean.TRUE);keys.add(proof.field().fieldKey());
        activeScope=scope;active=proof;
        try{return observer.action(proof.originalOperation(),t,CroagunkPressureVent.Step.IMPACT);}
        finally{active=null;activeScope=null;}
    }
    /** Independent Pressure authority can read only actual original synchronous handoff; no remembered/forged callback. */
    Prior current(Scope scope,Object cue,int t){
        return live(t)&&active!=null&&activeScope!=null&&activeScope.sameRoot(scope)&&active.originalOperation()==cue&&active.tick()==t?active:null;
    }
    void retire(){if(server!=null&&server.method_18854()){retired=true;active=null;activeScope=null;}}
}
