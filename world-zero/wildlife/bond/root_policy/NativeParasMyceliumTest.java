package origins.partybond.root;
import static origins.partybond.root.NativeSouthernDirect.*;
final class NativeParasMyceliumTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeParasMycelium.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(!off.advance(0)&&!off.primary(null,null,0));
    ok(NativeParasMycelium.low(10.99f,20)&&!NativeParasMycelium.low(11,20)&&!NativeParasMycelium.low(0,20)&&NativeParasMycelium.each(4000)==560&&NativeParasMycelium.each(0)==0);
    ok(Skill.SAND_SPIT.pct==118&&Skill.SAND_SPIT.range==15&&Skill.VULPIX_EMBER.pct==115&&Skill.VULPIX_EMBER.cast==5);
    ok(Skill.LEECH_LIFE.pct==112&&Skill.LEECH_LIFE.cast==6&&Skill.LEECH_LIFE.range==3&&Skill.POLLEN_PUFF.pct==110&&Skill.POLLEN_PUFF.cast==7&&Skill.POLLEN_PUFF.lane.cd==140);
    ok(Skill.MUD_SLAP.pct==102&&Skill.MUD_SLAP.range==9&&Skill.DIGLETT_SCRATCH.pct==136&&Skill.DIGLETT_SCRATCH.range==2.4);
    ok(slow(Skill.MUD_SLAP,Kind.NORMAL,false)==12&&duration(Skill.MUD_SLAP,Kind.NORMAL,false)==20&&slow(Skill.MUD_SLAP,Kind.ELITE,false)==5&&duration(Skill.MUD_SLAP,Kind.ELITE,false)==15&&slow(Skill.MUD_SLAP,Kind.BOSS,false)==0);
    ok(NativeSouthernHealing.Skill.POLLEN.lane==Skill.POLLEN_PUFF.lane&&NativeSouthernHealing.pct(NativeSouthernHealing.Skill.POLLEN,false)==100);
    System.out.println("PASS F085/F086/F087/F090 native direct/ally branches OFF; Paras112+25% H, shared Pollen 110/100, Mycelium<55 +14%H twice; Diglett102/136 with12/5 slow");
 }
}
