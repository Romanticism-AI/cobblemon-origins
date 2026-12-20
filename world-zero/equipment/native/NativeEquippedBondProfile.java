package origins.equipment;

import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_1304;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.equipment.EquippedProfileFence.*;

/** OFF narrow reader: actual physical feet/chest only. No logical jewelry, craft writes, class changes or authentication issuer. */
public final class NativeEquippedBondProfile{
    public interface Authority{
        // Must supply current boot-bound auth, already loaded effective saved equip head and canonical earned ledger.
        // No I/O, Java reentrancy, reads from a packet, or reconstructed marker authority on the server thread.
        Admission current(MinecraftServer server,class_3218 world,class_3222 actor,Slot slot,int tick);
    }
    public record Admission(UUID savedWorld,Object authenticatedSession,Object loadedProfileRevision,Saved current,class_1799 issuedReference){}
    public static final class Verified {
        private final Saved durable;
        private final Object authenticatedSession,loadedProfileRevision;
        private final class_1799 exactPhysicalSlot;
        private final int tick;
        private Verified(Saved durable,Object session,Object profile,class_1799 stack,int tick){
            this.durable=durable;authenticatedSession=session;loadedProfileRevision=profile;exactPhysicalSlot=stack;this.tick=tick;
        }
        public Saved durable(){return durable;}
        public Object authenticatedSession(){return authenticatedSession;}
        public Object loadedProfileRevision(){return loadedProfileRevision;}
        public class_1799 exactPhysicalSlot(){return exactPhysicalSlot;}
        public int tick(){return tick;}
    }
    private final MinecraftServer server;
    private final Authority authority;
    private boolean reading;
    private NativeEquippedBondProfile(MinecraftServer server,Authority authority){this.server=server;this.authority=authority;}
    public static NativeEquippedBondProfile candidateOnly(boolean requested,MinecraftServer server,Authority authority){
        return requested&&server!=null&&authority!=null&&server.method_18854()?new NativeEquippedBondProfile(server,authority)
            :new NativeEquippedBondProfile(null,null);
    }
    public Verified exact(class_3218 world,class_3222 actor,Slot slot,int tick){
        if(server==null||reading||!server.method_18854()||!nativeScope(world,actor,slot,tick))return null;
        reading=true;
        try{
            var a=sample(world,actor,slot,tick);
            var b=sample(world,actor,slot,tick);
            if(!confirms(a,b)||!nativeScope(world,actor,slot,tick))return null;
            var nativeStack=armor(actor,slot);
            if(nativeStack!=b.physical().exactSlotStack()||!b.nativeLedger().equals(ledger(actor)))return null;
            return new Verified(b.durable(),b.session(),b.profileRevision(),nativeStack,tick);
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{reading=false;}
    }
    private boolean nativeScope(class_3218 w,class_3222 p,Slot slot,int tick){
        return w!=null&&p!=null&&slot!=null&&tick>=0&&server.method_3780()==tick&&w.method_8503()==server
            &&server.method_3860()&&server.method_3828()&&server.method_43500()&&!server.method_3724()
            &&w.method_27983().equals(class_1937.field_25179)&&p.method_37908()==w&&!p.method_31481()&&p.method_5805()
            &&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p
            &&p.field_13974.method_14257()==class_1934.field_9216;
    }
    private Read sample(class_3218 w,class_3222 p,Slot slot,int tick){
        var a=authority.current(server,w,p,slot,tick);
        if(a==null||a.current==null||!a.current.valid()||a.authenticatedSession==null||a.loadedProfileRevision==null
            ||a.issuedReference==null||!a.current.world().equals(a.savedWorld)||!p.method_5667().equals(a.current.owner())
            ||a.current.slot()!=slot||!nativeScope(w,p,slot,tick))return null;
        var l=ledger(p);if(l==null||!l.equals(a.current.earned()))return null;
        var inv=p.method_31548();var actual=armor(p,slot);
        if(actual==null||actual.method_7960()||inv.method_5438(slot.index)!=actual)return null;
        class_1799[] snapshot=new class_1799[41];
        for(int i=0;i<snapshot.length;i++){
            var present=inv.method_5438(i);if(present==null)return null;
            snapshot[i]=present.method_7972();
        }
        var saved=a.current;
        var nativeWitness=NativeEquipmentEvidence.observeCustody(i->snapshot[i],saved.owner(),saved.instance(),saved.custodyEpoch(),
                                                                  a.issuedReference.method_7972(),w.method_30349());
        if(nativeWitness==null||armor(p,slot)!=actual||p.method_31548()!=inv
            ||!class_1799.method_31577(actual,snapshot[slot.index]))return null;
        var x=nativeWitness.evidence();
        return new Read(server,w,p,a.authenticatedSession,a.loadedProfileRevision,tick,saved,l,
            new Physical(x.inventoryIndex(),x.owner(),x.instance(),nativeWitness.epoch(),x.item(),x.family(),x.species(),x.grade(),
                         x.identityEvidence(),actual));
    }
    private static class_1799 armor(class_3222 p,Slot slot){
        return p.method_6118(slot==Slot.FEET?class_1304.field_6166:class_1304.field_6174);
    }
    private Ledger ledger(class_3222 p){
        var board=server.method_3845();
        if(score(board,class_9015.method_55422("#armed"),"owca_gate")!=1
           ||score(board,class_9015.method_55422("#talents"),"owtal_gate")!=1||score(board,p,"owca_death")!=0)return null;
        var n=new Ledger(score(board,p,"owzp_class"),score(board,p,"owzp_lv"),score(board,p,"owzp_xp"),score(board,p,"owzp_pt"),
                         score(board,p,"owzp_t2"),score(board,p,"owzp_t4"),score(board,p,"owzp_t7"),score(board,p,"owzp_t10"));
        return n.valid()?n:null;
    }
    private static int score(net.minecraft.class_269 b,class_9015 who,String k){
        var o=b.method_1170(k);var n=o==null?null:b.method_55430(who,o);
        return n==null?Integer.MIN_VALUE:n.method_55397();
    }
}
