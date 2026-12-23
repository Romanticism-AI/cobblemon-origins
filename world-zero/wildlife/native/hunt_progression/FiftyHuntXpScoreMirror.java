package origins.huntxp;

import java.util.List;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_269;
import net.minecraft.class_274;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_9015;

/** A durable native XP record is authoritative; legacy scoreboard values are
 * absolute mirrors only. A partial mirror can be reconciled under the same
 * exclusive freeze, never credited by incrementing. No registration. */
final class FiftyHuntXpScoreMirror {
    enum Result{OFF,REFUSED,COMPLETE,HELD}
    record Values(int xp,int level,int points){}
    interface Port{
        boolean exactFreeze();
        Values read();
        boolean xp(int value);
        boolean level(int value);
        boolean points(int value);
    }
    static boolean admissible(Values v,FiftyHuntXpPersistentProfile p){
        return v!=null&&p!=null&&p.valid()&&(v.xp()==p.previousXp()||v.xp()==p.xp())
            &&(v.level()==p.previousLevel()||v.level()==p.level())&&(v.points()==p.previousPoints()||v.points()==p.points());
    }
    static Result reconcile(Port port,FiftyHuntXpPersistentProfile p){
        if(port==null||p==null||!p.valid())return Result.REFUSED;
        boolean started=false;
        try{
            if(!port.exactFreeze()||!admissible(port.read(),p))return Result.REFUSED;
            var target=new Values(p.xp(),p.level(),p.points());if(target.equals(port.read())&&port.exactFreeze())return Result.COMPLETE;
            started=true;
            var v=port.read();if(v==null)return Result.HELD;
            if(v.xp()!=p.xp()&&!port.xp(p.xp()))return Result.HELD;
            if(!port.exactFreeze()||!admissible(port.read(),p))return Result.HELD;
            v=port.read();if(v.level()!=p.level()&&!port.level(p.level()))return Result.HELD;
            if(!port.exactFreeze()||!admissible(port.read(),p))return Result.HELD;
            v=port.read();if(v.points()!=p.points()&&!port.points(p.points()))return Result.HELD;
            return port.exactFreeze()&&target.equals(port.read())?Result.COMPLETE:Result.HELD;
        }catch(RuntimeException|LinkageError denied){return started?Result.HELD:Result.REFUSED;}
    }
    interface Host{
        /** Future exact current host must retain independent original victory,
         * verified saved record, owner freeze and no legacy writer. */
        boolean exactDurableFrozen(class_3218 world,class_3222 player,FiftyHuntXpNativeSave.DurableProof proof);
    }
    private final Host host;private final AttachmentType<FiftyHuntXpPersistentProfile> type;
    private FiftyHuntXpScoreMirror(Host h,AttachmentType<FiftyHuntXpPersistentProfile> t){host=h;type=t;}
    static FiftyHuntXpScoreMirror candidateOnly(boolean enabled,Host h,AttachmentType<FiftyHuntXpPersistentProfile> t){
        if(!enabled)return new FiftyHuntXpScoreMirror(null,null);
        if(h==null||!FiftyHuntXpNativeSave.descriptor(t))throw new IllegalArgumentException("exact native mirror host required");
        return new FiftyHuntXpScoreMirror(h,t);
    }
    private static int get(class_269 b,class_9015 who,String name){
        var o=b.method_1170(name);if(o==null||o.method_1116()!=class_274.field_1468)return Integer.MIN_VALUE;
        var v=b.method_55430(who,o);return v==null?Integer.MIN_VALUE:v.method_55397();
    }
    private static boolean set(class_269 b,class_9015 who,String name,int value){
        var o=b.method_1170(name);if(o==null||o.method_1116()!=class_274.field_1468||get(b,who,name)==Integer.MIN_VALUE)return false;
        b.method_55425(who,o,false).method_55410(value);return get(b,who,name)==value;
    }
    static final class MirrorProof {
        private final FiftyHuntXpNativeSave.DurableProof durable;private final Object player;private final int tick;
        private MirrorProof(FiftyHuntXpNativeSave.DurableProof d,Object p,int t){durable=d;player=p;tick=t;}
        boolean exact(FiftyHuntXpNativeSave.DurableProof d){return durable==d&&player!=null&&tick>=0;}
    }
    /** Read-only exact mirror checks after a durable release or fresh native
     * playerdata readback; never recreates missing score or mutates it. */
    static boolean currentExact(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,AttachmentType<FiftyHuntXpPersistentProfile> type){
        if(w==null||a==null||proof==null||!FiftyHuntXpNativeSave.descriptor(type))return false;
        var p=proof.mark();var s=w.method_8503();var b=w.method_8428();var survey=class_9015.method_55422("#survey");var armed=class_9015.method_55422("#armed");
        try{return p!=null&&p.valid()&&p.owner().equals(a.method_5667())&&s.method_18854()&&a.method_37908()==w&&s.method_3760().method_14602(a.method_5667())==a&&a.method_5805()&&p.equals(((AttachmentTarget)a).getAttached(type))
             &&get(b,a,"owz_realm")==p.realm()&&get(b,a,"owpa_home")==p.realm()&&get(b,a,"owzp_class")==p.role()&&get(b,a,"owxw_xp_step")==3&&get(b,a,"owxw_r"+p.realm())==4
             &&get(b,a,"owz_entry_safe")==0&&get(b,survey,"owsuv_gate")==0&&(get(b,a,"owsuv_step")==Integer.MIN_VALUE||get(b,a,"owsuv_step")==0)
             &&get(b,armed,"owca_gate")==1&&get(b,armed,"owpa_gate")==1&&get(b,a,"owzp_xp")==p.xp()&&get(b,a,"owzp_lv")==p.level()&&get(b,a,"owzp_pt")==p.points()
             &&p.talents().equals(List.of(get(b,a,"owzp_t2"),get(b,a,"owzp_t4"),get(b,a,"owzp_t7"),get(b,a,"owzp_t10")));
        }catch(RuntimeException|LinkageError refused){return false;}
    }
    static MirrorProof observeExact(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof p,AttachmentType<FiftyHuntXpPersistentProfile> type){return currentExact(w,a,p,type)?new MirrorProof(p,a,w.method_8503().method_3780()):null;}
    MirrorProof nativeProof(class_3218 w,class_3222 player,FiftyHuntXpNativeSave.DurableProof proof){
        if(mirror(w,player,proof)!=Result.COMPLETE)return null;
        if(!host.exactDurableFrozen(w,player,proof))return null;
        return new MirrorProof(proof,player,w.method_8503().method_3780());
    }
    Result mirror(class_3218 w,class_3222 player,FiftyHuntXpNativeSave.DurableProof proof){
        if(host==null)return Result.OFF;
        if(w==null||player==null||proof==null)return Result.REFUSED;
        var p=proof.mark();if(p==null||!p.valid()||!p.owner().equals(player.method_5667()))return Result.REFUSED;
        var s=w.method_8503();var b=w.method_8428();var actor=(AttachmentTarget)player;
        var survey=class_9015.method_55422("#survey");var armed=class_9015.method_55422("#armed");
        return reconcile(new Port(){
            public boolean exactFreeze(){
                return s.method_18854()&&s.method_3828()&&s.method_43500()&&!s.method_3724()
                    &&player.method_37908()==w&&s.method_3760().method_14602(player.method_5667())==player&&player.method_5805()
                    &&p.equals(actor.getAttached(type))&&host.exactDurableFrozen(w,player,proof)
                    &&get(b,player,"owz_realm")==p.realm()&&get(b,player,"owpa_home")==p.realm()
                    &&get(b,player,"owzp_class")==p.role()&&get(b,player,"owxw_xp_step")==3&&get(b,player,"owxw_r"+p.realm())==4
                    &&get(b,player,"owz_entry_safe")==0&&get(b,survey,"owsuv_gate")==0
                    &&(get(b,player,"owsuv_step")==Integer.MIN_VALUE||get(b,player,"owsuv_step")==0)
                    &&get(b,armed,"owca_gate")==1&&get(b,armed,"owpa_gate")==1
                    &&p.talents().equals(List.of(get(b,player,"owzp_t2"),get(b,player,"owzp_t4"),get(b,player,"owzp_t7"),get(b,player,"owzp_t10")));
            }
            public Values read(){return new Values(get(b,player,"owzp_xp"),get(b,player,"owzp_lv"),get(b,player,"owzp_pt"));}
            public boolean xp(int n){return set(b,player,"owzp_xp",n);}
            public boolean level(int n){return set(b,player,"owzp_lv",n);}
            public boolean points(int n){return set(b,player,"owzp_pt",n);}
        },p);
    }
}
