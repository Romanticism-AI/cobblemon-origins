package origins.partybond.root;

import java.util.UUID;
import net.minecraft.class_1324;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_5134;
import static origins.partybond.root.NativeF023SlowLeaseBank.*;

final class NativeF023SlowLeaseBankTest {
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();
        Object world=new Object(),room=new Object(),entity=new Object();
        class_1324 a=new class_1324(class_5134.field_23719,x->{});
        a.method_6192(.5);var target=new Target(world,entity,UUID.randomUUID(),room,a,true);
        boolean[] valid={true};var auth=new Authority(){
            public boolean tick(Object w,int t){return w==world&&t>=0;}
            public boolean current(Target t,int x){return valid[0]&&t.same(target);}
        };
        var bank=new NativeF023SlowLeaseBank(true,world,auth);
        ok(bank.apply(target,8,20,10)==Result.APPLIED&&Math.abs(a.method_6194()-.46)<1e-12);
        ok(bank.advance(11));ok(bank.apply(target,15,40,11)==Result.APPLIED&&Math.abs(a.method_6194()-.425)<1e-12);
        ok(bank.apply(target,8,20,11)==Result.KEPT&&Math.abs(a.method_6194()-.425)<1e-12);
        for(int i=12;i<51;i++)ok(bank.advance(i));
        ok(Math.abs(a.method_6194()-.425)<1e-12&&bank.advance(51)&&a.method_6194()==.5);
        ok(bank.apply(target,8,20,51)==Result.APPLIED);
        valid[0]=false;ok(bank.advance(52)&&a.method_6194()==.5);valid[0]=true;
        ok(bank.apply(target,15,40,52)==Result.APPLIED&&!bank.advance(54)&&a.method_6194()==.5);
        ok(bank.apply(target,15,40,54)==Result.OFF);
        bank=new NativeF023SlowLeaseBank(true,world,auth);
        ok(bank.apply(target,15,20,100)==Result.REFUSED&&bank.apply(target,15,40,100)==Result.APPLIED);
        bank.close();ok(a.method_6194()==.5);
        bank=new NativeF023SlowLeaseBank(true,world,auth);
        ok(!bank.canOffer(Source.F037_REEL,target,35,40,110)&&bank.canOffer(Source.F037_REEL,target,35,30,110));
        ok(bank.apply(Source.F037_STRING,target,22,40,110)==Result.APPLIED&&Math.abs(a.method_6194()-.39)<1e-12);
        ok(bank.apply(Source.F023_SILK_LINE,target,15,40,110)==Result.KEPT&&Math.abs(a.method_6194()-.39)<1e-12);
        ok(bank.apply(Source.F037_REEL,target,35,30,110)==Result.APPLIED&&Math.abs(a.method_6194()-.325)<1e-12);
        ok(bank.apply(Source.F037_STRING,target,10,20,110)==Result.KEPT);
        for(int i=111;i<140;i++)ok(bank.advance(i));
        ok(bank.advance(140)&&a.method_6194()==.5);
        bank.close();
        ok(NativeF023SlowLeaseBank.reviewed(Source.F039_LOW_SWEEP,20,30)&&NativeF023SlowLeaseBank.reviewed(Source.F039_LOW_SWEEP,10,20)
            &&!NativeF023SlowLeaseBank.reviewed(Source.F039_LOW_SWEEP,20,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F048_COTTON_SPORE,20,40)
            &&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F048_COTTON_SPORE,10,20)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F048_COTTON_SPORE,20,30)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F048_COTTON_SPORE,15,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F049_GREEN_POWDER,15,20)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F049_GREEN_POWDER,15,40)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F049_GREEN_POWDER,10,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,15,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,7,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,15,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,7,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F071_SCALDING_REST,25,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F071_SCALDING_REST,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F071_SCALDING_REST,25,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F070_CONSTRICT,35,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F070_CONSTRICT,15,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F070_CONSTRICT,35,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F069_RUBBLE_FAN,25,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F069_RUBBLE_FAN,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F069_RUBBLE_FAN,25,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F068_HEADLONG_CLAMP,30,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F068_HEADLONG_CLAMP,15,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F068_HEADLONG_CLAMP,30,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F064_CLIFF_STRIKE,20,30)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F064_CLIFF_STRIKE,10,15)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F064_CLIFF_STRIKE,20,15)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F064_CLIFF_STRIKE,10,20));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F063_ROCK_FURROW,18,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F063_ROCK_FURROW,8,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F063_ROCK_FURROW,18,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F063_ROCK_FURROW,8,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F062_VENOM_SILK,20,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F062_VENOM_SILK,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F062_VENOM_SILK,20,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F062_VENOM_SILK,10,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F059_FEATHER_WAKE,20,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F059_FEATHER_WAKE,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F059_FEATHER_WAKE,20,20)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F059_TERRITORY_SWEEP,15,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F059_TERRITORY_SWEEP,15,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,25,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,25,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,10,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F057_STUN_SPORE,30,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F057_STUN_SPORE,15,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F057_STUN_SPORE,30,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F057_STUN_SPORE,15,40));
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F050_NUZZLE,24,40)
            &&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F050_NUZZLE,12,20)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F050_NUZZLE,24,20)
            &&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F050_NUZZLE,12,40));
        // F090's reviewed elite Mud Slap 5% and F085's Pit Marker 9% must reach the exact native primitive.
        bank=new NativeF023SlowLeaseBank(true,world,auth);
        ok(bank.canOffer(Source.F090_MUD_SLAP,target,5,15,200)&&!bank.canOffer(Source.F090_MUD_SLAP,target,5,20,200));
        ok(bank.apply(Source.F090_MUD_SLAP,target,5,15,200)==Result.APPLIED&&Math.abs(a.method_6194()-.475)<1e-12);
        ok(bank.advance(201)&&bank.canOffer(Source.F085_PIT_MARKER,target,9,20,201)&&!bank.canOffer(Source.F085_PIT_MARKER,target,9,30,201));
        ok(bank.apply(Source.F085_PIT_MARKER,target,9,20,201)==Result.APPLIED&&Math.abs(a.method_6194()-.455)<1e-12);
        ok(bank.apply(Source.F090_MUD_SLAP,target,5,15,201)==Result.KEPT&&Math.abs(a.method_6194()-.455)<1e-12);
        ok(bank.apply(Source.F085_PIT_MARKER,target,9,20,201)==Result.KEPT);
        for(int tick=202;tick<221;tick++)ok(bank.advance(tick));
        ok(bank.advance(221)&&a.method_6194()==.5);bank.close();
        ok(NativeF023SlowLeaseBank.reviewed(Source.CORRECTED_F069_RUBBLE_FAN,25,40)&&NativeF023SlowLeaseBank.reviewed(Source.CORRECTED_F069_RUBBLE_FAN,10,20)&&!NativeF023SlowLeaseBank.reviewed(Source.CORRECTED_F069_RUBBLE_FAN,25,20));
        // Exhaustive union agreement: future reviewed source lanes must remain executable by the native primitive and vice versa.
        for(int percent=-1;percent<=100;percent++){
            boolean allowed=false;for(var source:Source.values())for(int ticks=0;ticks<=40;ticks++)allowed|=NativeF023SlowLeaseBank.reviewed(source,percent,ticks);
            ok(allowed==NativeExactMovementSlow.supportedPercent(percent));
        }
        System.out.println("PASS F023 exact native temporary strongest-only ledger, no refresh, inclusive expiry, invalidation, missed tick and close cleanup; all reviewed percentage lanes match primitive");
    }
}
