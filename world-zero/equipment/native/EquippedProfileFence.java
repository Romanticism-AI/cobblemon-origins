package origins.equipment;

import java.util.UUID;

/** Exact durable equip identity and persisted canonical points; pure, no issuer, save writer or runtime mount. */
public final class EquippedProfileFence{
    private EquippedProfileFence(){}
    public enum Slot{
        FEET("feet",36,"origins_signature:f028/trackplate_greaves","F028","cobblemon:swinub",1),
        CHEST("chest",38,"origins_signature:f033/riveted_oreguard","F033","cobblemon:aron",2);
        public final String key,item,family,species;public final int index,grade;
        Slot(String key,int index,String item,String family,String species,int grade){
            this.key=key;this.index=index;this.item=item;this.family=family;this.species=species;this.grade=grade;
        }
    }
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45};
    public record Ledger(int role,int level,int xp,int banked,int tier2,int tier4,int tier7,int tier10){
        public boolean valid(){
            if(role<1||role>5||level<1||level>10||xp<XP[level-1]||xp>(level==10?45:XP[level]-1)
                ||banked<0||banked>9)return false;
            int[] choices={tier2,tier4,tier7,tier10},tiers={2,4,7,10};int paid=0;
            for(int i=0;i<choices.length;i++){
                int x=choices[i];
                if(x<0||x>2||x!=0&&level<tiers[i])return false;
                if(x!=0)paid++;
            }
            return banked+paid==level-1;
        }
        public int selected(int tier){
            return !valid()?0:switch(tier){case 2->tier2;case 4->tier4;case 7->tier7;case 10->tier10;default->0;};
        }
    }
    /** Generation is accepted equipment request ID. Guild/companion affinity and login are separate native attestations. */
    public record Saved(UUID world,UUID owner,Slot slot,UUID instance,UUID generation,long custodyEpoch,
                        String issuedFingerprint,Ledger earned){
        public boolean valid(){
            return real(world)&&real(owner)&&slot!=null&&real(instance)&&real(generation)&&custodyEpoch>0
                &&issuedFingerprint!=null&&issuedFingerprint.matches("[a-f0-9]{64}")&&earned!=null&&earned.valid();
        }
    }
    public record Physical(int index,UUID owner,UUID instance,long epoch,String item,String family,String species,
                           int grade,String fingerprint,Object exactSlotStack){}
    public record Read(Object server,Object world,Object actor,Object session,Object profileRevision,int tick,Saved durable,
                       Ledger nativeLedger,Physical physical){}
    private static boolean real(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    /** Two exact live observations. Durable values can deserialize again; ephemeral session/profile/stack cannot. */
    public static boolean confirms(Read first,Read last){
        if(first==null||last==null||first.tick<0||first.tick!=last.tick||first.server==null||first.server!=last.server
           ||first.world==null||first.world!=last.world||first.actor==null||first.actor!=last.actor
           ||first.session==null||first.session!=last.session||first.profileRevision==null||first.profileRevision!=last.profileRevision
           ||first.durable==null||!first.durable.valid()||!first.durable.equals(last.durable)
           ||!first.durable.earned.equals(first.nativeLedger)||!first.nativeLedger.equals(last.nativeLedger))return false;
        var s=first.durable;var x=first.physical;var y=last.physical;
        return x!=null&&x.equals(y)&&x.exactSlotStack!=null&&x.exactSlotStack==y.exactSlotStack&&x.index==s.slot.index
            &&s.owner.equals(x.owner)&&s.instance.equals(x.instance)&&s.custodyEpoch==x.epoch&&s.slot.item.equals(x.item)
            &&s.slot.family.equals(x.family)&&s.slot.species.equals(x.species)&&s.slot.grade==x.grade&&s.issuedFingerprint.equals(x.fingerprint);
    }
}
