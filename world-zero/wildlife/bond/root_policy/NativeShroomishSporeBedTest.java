package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeShroomishSporeBed.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeShroomishSporeBedTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);var bank=new Bank(false,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM)==State.OFF&&!bank.advance(1)&&CAST==6&&CD==160&&LIFE==120&&INTERVAL==40);
        ok(nominal(1000)==180&&nominal(999)==179&&nominal(0)==0&&nominal(1000001)==0);
        var b=new Bed(UUID.randomUUID(),UUID.randomUUID(),null,null,null,new V(0,64,0),100);
        ok(b.due(100)==140&&b.due(140)==140&&b.due(141)==180&&b.due(180)==180&&b.due(181)==220&&b.due(220)==220&&b.due(221)==-1&&b.end()==220);
        System.out.println("PASS F057 native closed one Spore Bed owner/6t/160t, 18% H periodic at exact +40/+80/+120, no direct proc, shared bank OFF");
    }
}
