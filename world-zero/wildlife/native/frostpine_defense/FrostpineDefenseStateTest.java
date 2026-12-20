package origins.frostpine.defense;

final class FrostpineDefenseStateTest {
    private static int passed;
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(passed+1));passed++;}
    private static final Object WILD=new Object(),SOURCE=new Object(),OTHER=new Object();
    private static FrostpineDefenseState seeded(int t){
        var s=new FrostpineDefenseState();
        s.before(t,WILD,SOURCE,20,5,true);
        return s;
    }
    private static FrostpineDefenseState hit(int t){
        var s=seeded(t);s.after(t,WILD,SOURCE,17,5,4,false,true);need(s.hasContact());return s;
    }
    private static void deny(float hp,float base,float damage,boolean block,boolean exact,Object who,Object src,int tick){
        var s=seeded(10);s.after(tick,who,src,hp,base,damage,block,exact);
        need(!s.hasContact());
    }
    public static void main(String[] args){
        deny(20,5,4,false,true,WILD,SOURCE,10); // shield/absorption or otherwise no actual HP loss
        deny(0,30,30,false,true,WILD,SOURCE,10); // lethal
        deny(17,5,4,true,true,WILD,SOURCE,10);
        deny(17,5,4,false,false,WILD,SOURCE,10); // wrong attacker, indirect or absent independent scope
        deny(17,5,4,false,true,OTHER,SOURCE,10);
        deny(17,5,4,false,true,WILD,OTHER,10);
        deny(17,5,4,false,true,WILD,SOURCE,11);
        deny(17,5,4,false,true,WILD,SOURCE,9);
        deny(15,5,3,false,true,WILD,SOURCE,10);
        deny(Float.NaN,5,4,false,true,WILD,SOURCE,10);
        deny(17,Float.NaN,4,false,true,WILD,SOURCE,10);
        deny(17,5,Float.NaN,false,true,WILD,SOURCE,10);
        deny(17,5,0,false,true,WILD,SOURCE,10);
        var noBefore=new FrostpineDefenseState();
        noBefore.after(10,WILD,SOURCE,17,5,4,false,true);
        need(!noBefore.hasContact());
        noBefore.before(10,WILD,SOURCE,20,5,false);
        noBefore.after(10,WILD,SOURCE,17,5,4,false,true);
        need(!noBefore.hasContact());
        var nested=seeded(10);
        nested.before(10,WILD,OTHER,20,5,false);
        nested.after(10,WILD,SOURCE,17,5,4,false,true);
        need(!nested.hasContact());
        var hostReentry=seeded(10);
        hostReentry.cancel(10);
        hostReentry.before(10,WILD,SOURCE,20,5,true);
        hostReentry.after(10,WILD,SOURCE,17,5,4,false,true);
        need(!hostReentry.hasContact());
        var sustained=hit(10);
        for(int t=10;t<18;t++)need(!sustained.endTick(t,WILD,true));
        need(sustained.endTick(18,WILD,true));
        need(!sustained.endTick(18,WILD,true));
        for(int t=19;t<70;t++){
            sustained.before(t,WILD,SOURCE,20,5,true);
            sustained.after(t,WILD,SOURCE,18,5,4,false,true);
            need(!sustained.endTick(t,WILD,true));
        }
        need(!sustained.endTick(70,WILD,true)&&!sustained.hasContact()); // no refresh reload/farming
        var leave=hit(10);
        need(!leave.endTick(11,WILD,false)&&!leave.hasContact()); // LOS/range/terrain loss
        for(int t=12;t<21;t++)need(!leave.endTick(t,WILD,true)); // reenter unprovoked
        leave.before(21,WILD,OTHER,20,5,true);
        leave.after(21,WILD,OTHER,18,5,4,false,true);
        for(int t=21;t<29;t++)need(!leave.endTick(t,WILD,true));
        need(leave.endTick(29,WILD,true));
        var lost=hit(10);
        need(!lost.endTick(12,WILD,true)&&!lost.hasContact()); // skipped sample cannot justify cue
        var changed=hit(10);
        need(!changed.endTick(11,OTHER,true)&&!changed.hasContact());
        var overflow=seeded(Integer.MAX_VALUE);
        overflow.after(Integer.MAX_VALUE,WILD,SOURCE,17,5,4,false,true);
        need(!overflow.hasContact());
        System.out.println(passed+" Frostpine exact damage and continuous disengagement assertions passed");
    }
}
