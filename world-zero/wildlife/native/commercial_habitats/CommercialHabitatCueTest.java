package origins.commercial.habitats;
import static origins.commercial.habitats.HabitatCueWindow.Zone.*;
import static origins.commercial.habitats.HabitatCueWindow.Decision.WAIT;
import static origins.commercial.habitats.HabitatCueWindow.Decision.END;
public final class CommercialHabitatCueTest {
    private static int n;
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(n+1));n++;}
    public static void main(String[] args){
        var b=new HabitatCueWindow(CommercialHabitat.BAGON);
        for(int t=0;t<20;t++)need(b.sample(t,CUE,false,true,false,true)==WAIT); // no outer crossing, no warning
        need(b.sample(20,EXIT,false,false,false,true)==WAIT);
        for(int t=21;t<28;t++)need(b.sample(t,CUE,false,t==21,t>21,true)==WAIT);
        need(b.sample(28,CUE,false,false,true,true)==HabitatCueWindow.Decision.CUE&&b.consume(28)&&!b.consume(28));
        need(b.sample(29,CUE,false,false,true,true)==END);
        b=new HabitatCueWindow(CommercialHabitat.BAGON);need(b.sample(1,EXIT,false,false,true,true)==WAIT);
        need(b.sample(2,CUE,false,true,false,true)==WAIT);need(b.sample(3,EXIT,false,false,true,true)==END);
        b=new HabitatCueWindow(CommercialHabitat.BAGON);need(b.sample(1,EXIT,false,false,true,true)==WAIT);
        need(b.sample(2,CUE,false,false,true,true)==WAIT);need(b.sample(3,CUE,false,true,true,true)==WAIT);
        b=new HabitatCueWindow(CommercialHabitat.BAGON);need(b.sample(1,EXIT,false,false,true,true)==WAIT);
        need(b.sample(3,CUE,false,true,true,true)==END);
        b=new HabitatCueWindow(CommercialHabitat.BAGON);need(b.sample(1,EXIT,false,true,true,true)==WAIT);
        need(b.sample(2,TRANSIT,false,true,false,true)==WAIT);need(b.sample(3,CUE,false,true,false,true)==WAIT);
        for(int t=4;t<=9;t++)need(b.sample(t,CUE,false,false,true,true)==WAIT);
        need(b.sample(10,CUE,false,false,true,true)==HabitatCueWindow.Decision.CUE);
        need(CommercialHabitat.BAGON.transit(-264.5,172,2137));
        need(!CommercialHabitat.BAGON.transit(-263.5,172,2137));
        need(!CommercialHabitat.MACHOP.transit(-264.5,172,2137));
        var v=new HabitatCueWindow(CommercialHabitat.VANILLITE);
        for(int t=0;t<20;t++)need(v.sample(t,CUE,false,false,true,true)==WAIT);
        for(int t=20;t<35;t++)need(v.sample(t,CUE,true,false,true,true)==WAIT);
        need(v.sample(35,CUE,true,false,true,true)==HabitatCueWindow.Decision.CUE&&v.consume(35));
        v=new HabitatCueWindow(CommercialHabitat.VANILLITE);need(v.sample(1,CUE,true,false,true,true)==WAIT);
        need(v.sample(2,CUE,true,false,false,true)==END);
        v=new HabitatCueWindow(CommercialHabitat.VANILLITE);need(v.sample(1,CUE,true,false,true,true)==WAIT);
        need(v.sample(2,CUE,true,false,true,false)==END);
        var m=new HabitatCueWindow(CommercialHabitat.MACHOP);
        for(int t=0;t<3;t++)need(m.sample(t,CUE,true,false,true,true)==WAIT);
        for(int t=3;t<16;t++)need(m.sample(t,CUE,false,false,true,true)==WAIT); // one bow is not two
        for(int t=16;t<19;t++)need(m.sample(t,CUE,true,false,true,true)==WAIT);
        for(int t=19;t<21;t++)need(m.sample(t,CUE,false,false,true,true)==WAIT);
        need(m.sample(21,CUE,false,false,true,true)==HabitatCueWindow.Decision.CUE&&m.consume(21)&&!m.consume(21));
        m=new HabitatCueWindow(CommercialHabitat.MACHOP);need(m.sample(0,CUE,true,false,true,true)==WAIT);
        need(m.sample(1,CUE,false,false,true,true)==END);
        m=new HabitatCueWindow(CommercialHabitat.MACHOP);for(int t=0;t<3;t++)need(m.sample(t,CUE,true,false,true,true)==WAIT);
        need(m.sample(3,CUE,false,false,true,true)==WAIT);need(m.sample(4,CUE,true,false,true,true)==END);
        for(var h:CommercialHabitat.values()){
            need(h.pins(CommercialHabitat.ARCHIVE,h.region));need(!h.pins("02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7",h.region));
            need(!h.pins(CommercialHabitat.ARCHIVE,"wrong"));need(h.playerLevel(h.realm,h.level)&&h.playerLevel(h.realm,10));
            need(!h.playerLevel(h.realm,h.level-1)&&!h.playerLevel(h.realm,11)&&!h.playerLevel(h.realm%3+1,10));
            var p=h.bed;need(h.bedPose(p.x()+.5,p.y()+(h.hover?.5:0),p.z()+.5,!h.hover));
            need(!h.bedPose(p.x()+.5,p.y(),p.z()+.5,h.hover));
            need(!h.bedPose(p.x()+1,p.y(),p.z(),!h.hover));
            var c=h.cue;need(CommercialHabitat.feet(c,c.x()+.5,c.y(),c.z()+.5));need(!CommercialHabitat.feet(c,c.x()+1,c.y(),c.z()+.5));
            need(Math.abs(h.cue.x()-h.exit.x())+Math.abs(h.cue.z()-h.exit.z())==1);
            need(h.treads.size()>=26&&h.rays.size()>=12);
        }
        need(CommercialHabitat.VANILLITE.hover&&!CommercialHabitat.BAGON.hover&&!CommercialHabitat.MACHOP.hover);
        var host=(CommercialNativeHabitatCue.PrivateHost)(a,c,d,e,f)->null;
        need(!host.approvedBagon(null,null,null,null,null,0));need(!host.approvedVanillite(null,null,null,null,null,0));need(!host.approvedMachop(null,null,null,null,null,0));
        need(CommercialNativeHabitatCue.armBagon(true,null,null,null,null,null)==null);
        need(CommercialNativeHabitatCue.armVanillite(true,null,null,null,null,null)==null);
        need(CommercialNativeHabitatCue.armMachop(true,null,null,null,null,null)==null);
        need(CommercialNativeHabitatCue.armBagonBound(true,null,null,null,null,null,null)==null);
        need(CommercialNativeHabitatCue.armMachopBound(true,null,null,null,null,null,null)==null);
        need(CommercialNativeHabitatCue.armVanilliteBound(true,null,null,null,null,null,null)==null);
        System.out.println(n+" exact raw site pins, distinct Bagon rush, Vanillite hover/quiet and Machop two-bow native OFF refusal cases passed");
    }
}
