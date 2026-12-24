package origins.partybond.root;

import net.minecraft.*;
import static origins.partybond.root.NativeGuardianSelfStance.*;

/** Actual stock native attribute instances, no actor, active cast or authorization. */
final class NativeGuardianSelfStanceTest {
    private static int count;
    private static void ok(boolean b){if(!b)throw new AssertionError("guardian stance "+count);count++;}
    public static void main(String[] unused){
        class_155.method_36208();class_2966.method_12851();
        var rhy=Kind.RHYHORN_HOLD_LINE;var sand=Kind.SANDSHREW_DEFENSE_CURL;
        ok(rhy.cast==6&&rhy.cooldown==300&&rhy.duration==80&&rhy.mitigation==23&&rhy.penalty==25&&rhy.halfAngle==55);
        ok(sand.cast==6&&sand.cooldown==200&&sand.duration==40&&sand.mitigation==32&&sand.penalty==35&&sand.halfAngle==180);
        ok(guardOperand(rhy,100,20,true,false,55)==77);
        ok(guardOperand(rhy,100,20,true,false,55.01)==100);
        ok(guardOperand(rhy,100,23,true,false,0)==100);
        ok(guardOperand(rhy,100,25,true,false,0)==100);
        ok(guardOperand(sand,100,18,true,false,180)==68);
        ok(guardOperand(sand,100,32,true,false,0)==100);
        ok(guardOperand(sand,100,0,false,false,0)==100);
        ok(guardOperand(sand,100,0,true,true,0)==100);
        ok(guardOperand(sand,100,0,true,false,Double.NaN)==100);
        ok(guardOperand(sand,100,0,true,false,181)==100);
        for(var kind:Kind.values()){
            long t=1L<<34;ok(kind.active(t,t)&&kind.active(t,t+kind.duration-1)&&!kind.active(t,t+kind.duration)&&!kind.active(t,t-1)&&!kind.active(Long.MAX_VALUE,Long.MAX_VALUE));
            var attribute=new class_1324(class_5134.field_23719,a->{});attribute.method_6192(.3);
            var foreign=new class_1322(class_2960.method_60654("origins_private:other_guardian_fixture"),.2,class_1322.class_1323.field_6331);attribute.method_26837(foreign);var durable=attribute.method_26839();double original=attribute.method_6194();
            var enemy=NativeExactMovementSlow.add(attribute,20);ok(enemy.result()==NativeExactMovementSlow.Result.APPLIED);double hostile=attribute.method_6194();
            var penalty=apply(attribute,kind);
            ok(penalty.result()==Result.APPLIED&&owns(penalty.lease())&&penalty.lease().kind()==kind);
            ok(Math.abs(attribute.method_6194()-hostile*(100-kind.penalty)/100.0)<=1e-12);
            ok(NativeExactMovementSlow.owns(enemy.lease())&&attribute.method_6199(foreign.comp_2447())==foreign&&durable.equals(attribute.method_26839()));
            ok(apply(attribute,kind==rhy?sand:rhy).result()==Result.FOREIGN);
            ok(remove(penalty.lease())==Result.REMOVED&&attribute.method_6194()==hostile&&NativeExactMovementSlow.owns(enemy.lease()));
            ok(NativeExactMovementSlow.remove(enemy.lease())==NativeExactMovementSlow.Result.REMOVED&&attribute.method_6194()==original&&durable.equals(attribute.method_26839()));
            var replacement=new class_1322(id(),-kind.penalty/100.0,class_1322.class_1323.field_6331);attribute.method_26835(replacement);
            ok(remove(penalty.lease())==Result.FOREIGN&&attribute.method_6199(id())==replacement);
        }
        ok(apply(null,rhy).result()==Result.REFUSED&&remove(null)==Result.REFUSED);
        var fail=new boolean[]{false};var attribute=new class_1324(class_5134.field_23719,a->{if(fail[0])throw new IllegalStateException("fixture callback failed");});attribute.method_6192(.3);fail[0]=true;
        var unknown=apply(attribute,rhy);ok(unknown.result()==Result.UNKNOWN);fail[0]=false;
        if(unknown.lease()!=null)remove(unknown.lease());
        ok(attribute.method_6199(id())==null);
        System.out.println("F081/F083 native self stance attribute and exact strongest-only guard operand checks="+count+"; no active cast/auth");
    }
}
