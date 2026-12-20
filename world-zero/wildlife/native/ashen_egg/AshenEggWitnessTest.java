package origins.nativeproof.ashenegg;

import java.util.*;

final class AshenEggWitnessTest {
    static UUID id(int n){return new UUID(0,n);}
    static final AshenEggWitness.Victory PIN=new AshenEggWitness.Victory(id(1),"a".repeat(32),
        id(2),id(3),id(4),List.of(id(5),id(6)),17,21,9_000_000_010L,9_000_000_110L);
    static final long START=PIN.acceptedWorldTick();
    static final List<AshenEggWitness.Cell> PADS=AshenEggWitness.PADS;
    static final AshenEggWitness.Cell DAIS=AshenEggWitness.DAIS;
    static final AshenEggWitness.Cell OTHER=new AshenEggWitness.Cell(204,161,2147);
    static void expect(boolean ok,String m){if(!ok)throw new AssertionError(m);}
    static AshenEggWitness.Seen copy(AshenEggWitness.Victory v,UUID a,long t,AshenEggWitness.Cell pad,
            AshenEggWitness.Cell packet,AshenEggWitness.Cell ray,int failure){
        return new AshenEggWitness.Seen(v,a,t,pad,packet,ray,
            failure!=1,failure!=2,failure!=3,failure!=4,failure!=5,failure!=6,failure!=7);
    }
    public static void main(String[] args)throws Exception{
        var o=new AshenEggWitness(PIN);
        for(int i=1;i<=7;i++)
            expect(o.inspect(copy(PIN,id(5),START+1,PADS.getFirst(),DAIS,DAIS,i)).isEmpty(),"native predicate "+i);
        expect(o.inspect(copy(PIN,id(5),START-1,PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),"before proven victory");
        expect(o.inspect(copy(PIN,id(5),PIN.expiresWorldTick(),PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),"closed lease");
        expect(o.inspect(copy(PIN,id(5),1,PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),"JVM-local tick after restart");
        expect(o.inspect(copy(PIN,id(5),START+2,PADS.getFirst(),DAIS,OTHER,0)).isEmpty(),"packet does not equal server first-hit");
        expect(o.inspect(copy(PIN,id(5),START+2,PADS.getFirst(),OTHER,DAIS,0)).isEmpty(),"clicking stone beneath calcite");
        expect(o.inspect(copy(PIN,id(5),START+2,PADS.getLast(),DAIS,DAIS,0)).isEmpty(),"other member's pad");
        expect(o.inspect(copy(PIN,id(7),START+2,PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),"unqualified participant");
        for(int variant=0;variant<5;variant++){
            var other=new AshenEggWitness.Victory(variant==0?id(40):PIN.deployment(),
                variant==1?"b".repeat(32):PIN.run(),variant==2?id(41):PIN.guardian(),
                variant==3?id(42):PIN.nativeBattle(),variant==4?id(43):PIN.faction(),
                PIN.owners(),PIN.ticket(),PIN.group(),START,PIN.expiresWorldTick());
            expect(o.inspect(copy(other,id(5),START+2,PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),
                "foreign deployment/run/guardian/battle/faction "+variant);
        }
        expect(o.samples().isEmpty(),"rejected candidates leave no observation");
        var a=o.inspect(copy(PIN,id(5),START+5,PADS.getFirst(),DAIS,DAIS,0)).orElseThrow();
        expect(a.role()==1&&a.victory().equals(PIN)&&a.observedWorldTick()==START+5,"receipt fixes old victory and person");
        expect(o.inspect(copy(PIN,id(5),START+7,PADS.getFirst(),DAIS,DAIS,0)).isEmpty(),"same owner replay");
        expect(o.inspect(copy(PIN,id(6),START+4,PADS.getLast(),DAIS,DAIS,0)).isEmpty(),"stale cross-seat chronology");
        var b=o.inspect(copy(PIN,id(6),START+8,PADS.getLast(),DAIS,DAIS,0)).orElseThrow();
        expect(b.role()==2&&b.victory().equals(PIN)&&!b.owner().equals(a.owner()),"second distinct bound winner");
        expect(o.samples().equals(List.of(a,b)),"only immutable samples retained");
        try{o.samples().clear();throw new AssertionError("mutable observations");}
        catch(UnsupportedOperationException expected){}
        o.retire();
        expect(o.samples().isEmpty()&&o.inspect(copy(PIN,id(6),START+9,PADS.getLast(),DAIS,DAIS,0)).isEmpty(),
            "retired observer does not continue");
        expect(AshenEggAction.reviewedCandidateOnly(false,null,null,null,null,null)==null,"factory remains off by default");
        System.out.println("Ashen historical victory/seat and bounded observation negatives pass. No native callback fired.");
    }
}
