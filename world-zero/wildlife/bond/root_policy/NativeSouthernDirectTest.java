package origins.partybond.root;
import static origins.partybond.root.NativeSouthernDirect.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import java.util.UUID;
final class NativeSouthernDirectTest {
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k).state()==State.OFF);
        ok(Skill.CHOMP.cast==5&&Skill.CHOMP.range==2.9&&Skill.CHOMP.pct==110&&Skill.CHOMP.lane.cd==80);
        ok(Skill.SCENT.cast==5&&Skill.SCENT.pct==105&&Skill.SCENT.range==15&&Skill.SCENT.lane.cd==80);
        ok(Skill.CAUTERIZE.cast==9&&Skill.CAUTERIZE.range==15&&Skill.CAUTERIZE.pct==125&&Skill.CAUTERIZE.lane.cd==200);
        ok(Skill.PEBBLE.cast==4&&Skill.PEBBLE.pct==85&&Skill.PEBBLE.range==11&&Skill.PEBBLE.lane.cd==80);
        ok(Skill.CALL.cast==6&&Skill.CALL.pct==70&&Skill.CALL.range==13&&Skill.CALL.lane.cd==140);
        ok(Skill.BOLT.cast==4&&Skill.BOLT.pct==105&&Skill.BOLT.range==14&&Skill.BOLT.lane.cd==80);
        ok(Skill.GRAVEL.cast==5&&Skill.GRAVEL.element==Element.ROCK&&Skill.GRAVEL.pct==105&&Skill.GRAVEL.range==3);
        var a=new Contact(null,UUID.randomUUID(),UUID.randomUUID(),Kind.NORMAL,new V(1,1,1));
        var mark=new Mark(a,Skill.SCENT,140);
        ok(exactMark(mark,a,139,Skill.SCENT)&&!exactMark(mark,a,140,Skill.SCENT)&&!exactMark(mark,a,139,Skill.CALL));
        ok(!exactMark(mark,new Contact(null,a.entity(),UUID.randomUUID(),Kind.NORMAL,a.at()),139,Skill.SCENT));
        ok(!exactMark(mark,new Contact(null,a.entity(),a.pokemon(),Kind.ELITE,a.at()),139,Skill.SCENT));
        ok(slow(Kind.NORMAL,true)==30&&duration(Kind.NORMAL,true)==40&&slow(Kind.ELITE,true)==15&&duration(Kind.ELITE,true)==20);
        ok(slow(Kind.BOSS,true)==0&&slow(Kind.IMMUNE,true)==0&&slow(Kind.NORMAL,false)==0);
        ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F073_CAUTERIZING_SHOT,30,40));
        ok(!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F073_CAUTERIZING_SHOT,30,20));
        System.out.println("PASS F072–F076 seven native direct candidate lanes: exact role/element/windup, Scent replace + marked-only slow, no unsupported combos");
    }
}
