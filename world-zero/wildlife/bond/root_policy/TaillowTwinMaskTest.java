package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.TaillowTwinMask.*;
import origins.partybond.root.SolosisPressureBook.Key;
final class TaillowTwinMaskTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){var m=new TaillowTwinMask();var a=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());var b=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());
        ok(m.prior(a)==Prior.NEW&&m.settle(a,true)&&m.prior(a)==Prior.HIT&&!m.settle(a,true)&&m.prior(new Key(a.entity(),a.pokemon(),new Object()))==Prior.ALIAS&&m.prior(new Key(UUID.randomUUID(),a.pokemon(),new Object()))==Prior.ALIAS);
        ok(m.prior(b)==Prior.NEW&&m.settle(b,false)&&m.prior(b)==Prior.MISS&&m.settle(b,true)&&m.prior(b)==Prior.HIT&&!m.settle(b,false));System.out.println("PASS F060 two pulses exact first positive mask, known miss may retry, distinct target and dual identity alias refusal");}
}
