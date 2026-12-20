package origins.equipment;

import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_1304;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/** OFF reserved Guardian proof. Does not create a role, canonical class score or gear item. */
public final class NativeReservedGuardianChest {
    public record Title(UUID world,UUID owner,UUID instance,UUID generation,long epoch,String fingerprint) {
        boolean valid(){return real(world)&&real(owner)&&real(instance)&&real(generation)&&epoch>0
            &&fingerprint!=null&&fingerprint.matches("[a-f0-9]{64}");}
    }
    public record Admission(UUID savedWorld,Object nativeSession,Object profileRevision,Object reservedGuardianGrant,
                            Title title,class_1799 trustedIssuedReference) {}
    public interface Authority{
        /** Current externally admitted authenticated Guardian only: no Warrior/other class alias.
         * Account login, native world/boot, slot generation and exact issued title must be independently verified. */
        Admission exact(MinecraftServer server,class_3218 world,class_3222 guardian,int tick);
    }
    public static final class Verified {
        private final Title title;
        private final Object nativeSession,profileRevision,guardianGrant;
        private final class_1799 exactStack;
        private Verified(Admission a,class_1799 s){
            title=a.title;nativeSession=a.nativeSession;profileRevision=a.profileRevision;guardianGrant=a.reservedGuardianGrant;exactStack=s;
        }
        public Title title(){return title;}
        public Object nativeSession(){return nativeSession;}
        public Object profileRevision(){return profileRevision;}
        public Object guardianGrant(){return guardianGrant;}
        public class_1799 exactStack(){return exactStack;}
    }
    private static final EquippedProfileFence.Slot CHEST=EquippedProfileFence.Slot.CHEST;
    private final MinecraftServer server;
    private final Authority authority;
    private boolean reading;
    private NativeReservedGuardianChest(MinecraftServer s,Authority a){server=s;authority=a;}
    public static NativeReservedGuardianChest candidateOnly(boolean on,MinecraftServer s,Authority a){
        return on&&s!=null&&s.method_18854()&&a!=null?new NativeReservedGuardianChest(s,a):new NativeReservedGuardianChest(null,null);
    }
    public Verified exact(class_3218 w,class_3222 p,int tick){
        if(server==null||reading||!server.method_18854()||!eligible(w,p,tick))return null;
        reading=true;
        try {
            var before=sample(w,p,tick);
            var after=sample(w,p,tick);
            if(before==null||after==null||!before.title.equals(after.title)||before.nativeSession!=after.nativeSession
                ||before.profileRevision!=after.profileRevision||before.guardianGrant!=after.guardianGrant||before.exactStack!=after.exactStack
                ||!eligible(w,p,tick)||p.method_6118(class_1304.field_6174)!=after.exactStack)return null;
            return after;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{reading=false;}
    }
    private Verified sample(class_3218 w,class_3222 p,int tick){
        var a=authority.exact(server,w,p,tick);
        if(a==null||a.title==null||!a.title.valid()||a.nativeSession==null||a.profileRevision==null||a.reservedGuardianGrant==null
            ||!a.title.owner.equals(p.method_5667())||!a.title.world.equals(a.savedWorld)||a.trustedIssuedReference==null
            ||!eligible(w,p,tick))return null;
        var inv=p.method_31548();var exact=p.method_6118(class_1304.field_6174);
        if(exact==null||exact.method_7960()||inv.method_5438(CHEST.index)!=exact)return null;
        class_1799[] copy=new class_1799[41];
        for(int i=0;i<copy.length;i++){var item=inv.method_5438(i);if(item==null)return null;copy[i]=item.method_7972();}
        var v=NativeEquipmentEvidence.observeCustody(i->copy[i],a.title.owner,a.title.instance,a.title.epoch,
                                                      a.trustedIssuedReference.method_7972(),w.method_30349());
        if(v==null||!exactChest(a.title,v.evidence().inventoryIndex(),v.epoch(),v.evidence().item(),v.evidence().slot(),v.evidence().family(),
              v.evidence().species(),v.evidence().grade(),v.evidence().identityEvidence())
              ||p.method_31548()!=inv||p.method_6118(class_1304.field_6174)!=exact||!class_1799.method_31577(exact,copy[CHEST.index]))return null;
        return new Verified(a,exact);
    }
    static boolean exactChest(Title d,int index,long epoch,String item,String slot,String family,String species,int grade,String proof){
        return d!=null&&d.valid()&&CHEST.index==index&&epoch==d.epoch&&CHEST.item.equals(item)&&CHEST.key.equals(slot)
            &&CHEST.family.equals(family)&&CHEST.species.equals(species)&&CHEST.grade==grade&&d.fingerprint.equals(proof);
    }
    private boolean eligible(class_3218 w,class_3222 p,int t){
        if(w==null||p==null||t<0||server.method_3780()!=t||!server.method_3860()||!server.method_3828()||server.method_3724()
            ||!server.method_43500()||w.method_8503()!=server||!w.method_27983().equals(class_1937.field_25179)||p.method_37908()!=w
            ||p.method_31481()||!p.method_5805()||p.field_13987==null||p.field_13987.method_32311()!=p
            ||p.field_13974.method_14257()!=class_1934.field_9216||server.method_3760().method_14602(p.method_5667())!=p)return false;
        var board=server.method_3845();var role=board.method_1170("owzp_class");
        if(role==null)return false; // exact canonical schema present, no assigned canonical role for this provisional seat
        var selected=board.method_55430(p,role);
        return permitsReservedSeat(selected==null?0:selected.method_55397());
    }
    static boolean permitsReservedSeat(int savedCanonicalRole){return savedCanonicalRole==0;}
    private static boolean real(UUID x){return x!=null&&(x.getLeastSignificantBits()!=0||x.getMostSignificantBits()!=0);}
}
