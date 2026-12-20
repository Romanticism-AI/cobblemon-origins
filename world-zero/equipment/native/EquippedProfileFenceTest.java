package origins.equipment;
import java.util.UUID;
import static origins.equipment.EquippedProfileFence.*;
public final class EquippedProfileFenceTest{
    private static void check(boolean okay){if(!okay)throw new AssertionError();}
    static final UUID WORLD=UUID.fromString("f927d9a3-4204-4340-88b5-c6b1576f1f78"), OWNER=UUID.fromString("26170e6f-dcfc-44a9-b7e9-440815749ce9"),
        ITEM=UUID.fromString("94a4eff5-7c9d-4b3e-8b2f-95cbfb773de9"), GEN=UUID.fromString("8322c639-b3c2-4ae0-9b0c-31fc340be0ea");
    static final String HASH="a".repeat(64);
    static final Ledger BOOK=new Ledger(3,4,6,1,2,1,0,0);
    static final Object SRV=new Object(), W=new Object(), A=new Object(), SESSION=new Object(), REV=new Object(), STACK=new Object();
    static Saved saved(UUID g,long epoch,Ledger l){return new Saved(WORLD,OWNER,Slot.FEET,ITEM,g,epoch,HASH,l);}
    static Read read(Saved d,Ledger l,Physical p){return new Read(SRV,W,A,SESSION,REV,242,d,l,p);}
    static Physical at(int i,long epoch,Object held){return new Physical(i,OWNER,ITEM,epoch,
            Slot.FEET.item,Slot.FEET.family,Slot.FEET.species,Slot.FEET.grade,HASH,held);}
    public static void main(String[] args){
        check(NativeEquippedBondProfile.candidateOnly(true,null,null).exact(null,null,Slot.FEET,1)==null);
        check(BOOK.valid()&&BOOK.selected(2)==2&&BOOK.selected(4)==1&&BOOK.selected(7)==0);
        check(!new Ledger(3,4,6,0,2,1,0,0).valid()); // no lost or phantom points
        check(!new Ledger(3,4,6,0,2,1,2,0).valid()); // no premature node
        check(!new Ledger(3,4,10,1,2,1,0,0).valid()); // XP belongs to canonical level 5
        check(!new Ledger(6,4,6,1,2,1,0,0).valid()); // reserved role, never minted here
        var committed=saved(GEN,3,BOOK);var earlier=read(committed,BOOK,at(36,3,STACK));
        var deserialized=saved(UUID.fromString(GEN.toString()),3,new Ledger(3,4,6,1,2,1,0,0));
        check(confirms(earlier,read(deserialized,BOOK,at(36,3,STACK))));
        check(!confirms(earlier,read(deserialized,BOOK,at(0,3,STACK)))); // carried, not worn
        check(!confirms(earlier,read(deserialized,BOOK,at(38,3,STACK)))); // wrong armor position
        check(!confirms(earlier,read(deserialized,BOOK,at(36,3,new Object())))); // replaced exact live slot identity
        check(!confirms(earlier,read(saved(UUID.randomUUID(),3,BOOK),BOOK,at(36,3,STACK)))); // remove/re-equip same serial
        check(!confirms(earlier,read(saved(GEN,4,BOOK),BOOK,at(36,4,STACK)))); // custody transfer, same position
        check(!confirms(earlier,read(deserialized,new Ledger(3,4,6,1,1,2,0,0),at(36,3,STACK))));
        check(!confirms(earlier,new Read(SRV,W,A,new Object(),REV,242,deserialized,BOOK,at(36,3,STACK)))); // old boot session
        check(!confirms(earlier,new Read(SRV,W,A,SESSION,new Object(),242,deserialized,BOOK,at(36,3,STACK))));
        check(!confirms(earlier,new Read(SRV,W,A,SESSION,REV,243,deserialized,BOOK,at(36,3,STACK))));
        var restarted=new Read(new Object(),new Object(),new Object(),new Object(),new Object(),2,deserialized,BOOK,at(36,3,new Object()));
        check(confirms(restarted,restarted)&&!confirms(earlier,restarted)); // value reload, no carryover authority
        System.out.println("PASS durable identity/value reload, exact feet slot, earned conservation, epoch/generation/boot ABA refusal");
    }
}
