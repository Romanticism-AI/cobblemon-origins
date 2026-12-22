package origins.partybond.root;
import java.io.IOException;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** OFF shared F079 per-owner actual combat Grain; only effective native hit/heal receipts arrive. */
final class PetililNativeGrainBank{
    private final Thread worker=Thread.currentThread();
    private NativeSouthernDirect.Scope scope;private int tick=-1;
    private UUID account;private class_3218 physicalWorld;private SouthernDirectCooldownLedger custody;
    private final Window window=new Window();
    static final class Window{
        private int count,expires=-1;private long revision;
        void advance(int t){if(t>=expires&&count>0){count=0;expires=-1;revision++;}}
        void gain(int t){advance(t);count=next(count);expires=t+360;revision++;}
        int count(){return count;}
        long revision(){return revision;}
        void clear(){if(count!=0||expires!=-1)revision++;count=0;expires=-1;}
    }
    private boolean terminal;
    private final Set<NativeWildDamageEvidence.FieldKey> damage=new HashSet<>();
    private final Set<Object> heals=Collections.newSetFromMap(new IdentityHashMap<>());
    boolean advance(NativeSouthernDirect.Scope s,int t){
        if(terminal||Thread.currentThread()!=worker||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.PETILIL||t<0||t>Integer.MAX_VALUE-360)return false;
        if(scope==null||!scope.same(s)||tick>=0&&(t<tick||t>tick+1))clear();
        scope=s;tick=t;window.advance(t);return true;}
    void clear(){if(Thread.currentThread()==worker){scope=null;tick=-1;window.clear();}}
    int count(NativeSouthernDirect.Scope s,int t){return advance(s,t)?window.count():0;}
    boolean bind(NativeSouthernDirect.Scope s,class_3222 owner,class_3218 world,SouthernDirectCooldownLedger ledger,int t){
        if(owner==null||world==null||ledger==null||owner.method_37908()!=world||!world.method_8503().method_18854()||world.method_8503().method_3780()!=t)return false;
        var id=owner.method_5667();if(account!=null&&(!account.equals(id)||physicalWorld!=world||custody!=ledger))return false;
        if(!advance(s,t))return false;account=id;physicalWorld=world;custody=ledger;return true;
    }
    static final class Snapshot{
        private final PetililNativeGrainBank bank;private final NativeSouthernDirect.Scope scope;private final long revision;private final int count;
        private Snapshot(PetililNativeGrainBank b,NativeSouthernDirect.Scope s,long r,int n){bank=b;scope=s;revision=r;count=n;}
        int count(){return count;}
    }
    Snapshot snapshot(NativeSouthernDirect.Scope s,int t){return advance(s,t)?new Snapshot(this,s,window.revision(),window.count()):null;}
    boolean still(Snapshot x,NativeSouthernDirect.Scope s,int t){return x!=null&&x.bank==this&&advance(s,t)&&x.scope.same(scope)&&x.revision==window.revision()&&x.count==window.count();}
    boolean spend(Snapshot x,NativeSouthernDirect.Scope s,NativePetililWard.SpendProof proof,int t){
        if(proof==null||proof.tick()!=t||x==null||proof.count()!=x.count||!still(x,s,t)||proof.owner()==null||!proof.owner().method_5667().equals(account)||proof.head()==null||proof.head().source()!=SouthernSupportWardBank.Source.INFUSION||proof.head().seat().donorActor()!=proof.owner())return false;
        window.clear();return true;
    }
    static int next(int count){return count<0||count>3?-1:Math.min(3,count+1);}
    private boolean earned(NativeSouthernDirect.Scope s,class_3222 owner,class_3218 w,SouthernDirectCooldownLedger l,int t)throws IOException{
        if(!bind(s,owner,w,l,t)||!w.method_8503().method_18854()||w.method_8503().method_3780()!=t||owner.method_37908()!=w||!owner.method_5805()||owner.method_31481())return false;
        long now=w.method_8510();var account=owner.method_5667();
        if(!l.ready(account,SouthernDirectCooldownLedger.Lane.SUN_GRAIN,now))return true; // legitimate hit under ICD, no grant
        var cd=l.reserve(account,s.root(),SouthernDirectCooldownLedger.Lane.SUN_GRAIN,now);
        if(cd==null||!l.retains(cd,now)||w.method_8510()!=now||!scope.same(s)){terminal=true;clear();return false;}
        window.gain(t);return true;}
    boolean earnField(NativeSouthernDirect.Scope s,class_3222 owner,class_3218 world,SouthernDirectCooldownLedger l,PokemonEntity target,NativeWildDamageEvidence.Evidence field,int t)throws IOException{
        if(field==null||target==null||!field.confirmedTarget(world,target,t)||damage.size()>=65536||!damage.add(field.fieldKey()))return false;
        return earned(s,owner,world,l,t);}
    boolean earnHeal(NativeSouthernDirect.Scope s,class_3222 owner,class_3218 world,SouthernDirectCooldownLedger l,NativeSouthernHealing.GrainHeal receipt,int t)throws IOException{
        if(receipt==null||receipt.tick()!=t||receipt.owner()!=owner||receipt.target()==null||receipt.operation()==null||!receipt.effective()||heals.size()>=65536||!heals.add(receipt.operation()))return false;
        return earned(s,owner,world,l,t);}
}
