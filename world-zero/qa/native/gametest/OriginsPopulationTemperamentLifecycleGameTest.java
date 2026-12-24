package origins.nativeproof;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.concurrent.atomic.AtomicBoolean;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Real stock brain ticks and melee on an isolated, registered mock player.
 * The fixture's boolean gate has no production native admission authority;
 * this class is never packaged in a runtime. */
@SuppressWarnings("removal")
public final class OriginsPopulationTemperamentLifecycleGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=230)
 public void aggressiveWarningAndGateLoss(class_4516 c){probe(c,CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=230)
 public void defensiveActualHitAndGateLoss(class_4516 c){probe(c,CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE);}
 private static void probe(class_4516 c,CorrectedOrdinarySiteCatalog.Temperament kind){
  var w=c.method_35943();var f=c.method_36052(new class_2338(2,2,2));int x=f.method_10263(),y=f.method_10264(),z=f.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:andesite")).orElseThrow().method_9564();
  for(int a=x-4;a<=x+5;a++)for(int b=z-4;b<=z+5;b++)w.method_8652(new class_2338(a,y-1,b),floor,3);
  var props=new PokemonProperties();props.setSpecies("cobblemon:swinub");props.setLevel(3);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  PokemonEntity e=props.createEntity(w,null);e.method_5977(true);e.method_5814(x+.5,y,z+1.5);e.method_5780(CorrectedOrdinarySpawnHost.MARKER);
  c.method_46226(w.method_18768(e),"native insertion failed");
  var gate=new AtomicBoolean(true);var actor=new class_3222[1];var start=new AtomicBoolean();
  float[] before={0},first={0};boolean[] armed={false};int[] firstLoss={-1};
  c.method_36003(5,()->{
   if(!start.compareAndSet(false,true))return;
   // Native GameTest's helper subclass hardcodes isCreative()=true.
   // A base ServerPlayerEntity with the same isolated EmbeddedChannel fixture
   // is needed to exercise actual native damage; no remote authentication.
   var server=w.method_8503();var profile=class_8792.method_53824(new GameProfile(UUID.randomUUID(),"tm_"+kind.name().toLowerCase(Locale.ROOT)),false);
   var p=new class_3222(server,w,profile.comp_1959(),profile.comp_1961());
   var connection=new class_2535(class_2598.field_11941);var channel=new EmbeddedChannel(connection);
   server.method_3760().method_14570(connection,p,profile);actor[0]=p;
   p.method_7336(class_1934.field_9216);p.method_5814(x+.5,y,z+.5);
   c.method_46226(channel.isOpen()&&!p.method_7337()&&!p.method_7325()&&p.field_13974.method_14257()==class_1934.field_9216,"real Adventure mock mode refused");
   c.method_46226(w.method_8503().method_3760().method_14602(p.method_5667())==p,"registered mock absent");
  });
  c.method_36003(75,()->{
   var p=actor[0];c.method_46226(p!=null,"fixture actor absent before AI release");
   // Genuine ServerPlayerEntity starts with sixty native invulnerability
   // ticks. Wait for actual progression; do not mutate this field.
   try{var spawnProtection=class_3222.class.getDeclaredField("field_13998");c.method_46226(spawnProtection.trySetAccessible()&&spawnProtection.getInt(p)<=0,"actual initial native invulnerability not expired");}catch(ReflectiveOperationException denied){throw new IllegalStateException(denied);}
   var site=new CorrectedOrdinarySiteCatalog.Site("fixture/bed-01","F028","cobblemon:swinub","articuno",3,"fixture","fixture","fixture","fixture",x,y,z+1,x,y,z,.7,.7,100,100,"any",0,List.of(),List.of(),kind);
   System.out.println("ORIGINS_POPULATION_TEMPERAMENT_PREINSTALL "+kind+" noAI="+e.method_5987()+" custom="+e.getBehavioursAreCustom()+" owner="+e.getPokemon().getOwnerUUID()+" behaviours="+e.getBehaviours()+" alive="+e.method_5805()+" removed="+e.method_31481()+" targetLinked="+(e.getPokemon().getEntity()==e));
   c.method_46226(CorrectedPopulationTemperament.install(e,p,site,gate::get),"native local brain installation refused");
   e.method_5977(false);before[0]=p.method_6032();first[0]=before[0];
   c.method_46226(!e.method_6121(p)&&p.method_6032()==before[0],"direct unauthorized native melee not denied");
  });
  for(int i=1;i<=100;i++){int tick=i;c.method_36003(75+i,()->{
    var p=actor[0];c.method_46226(p!=null,"fixture actor not initialized");
    if(kind==CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE&&tick==12){
      var src=p.method_48923().method_48802(p);c.method_46226(e.method_5643(src,1f)&&e.method_5805(),"actual stock mock provocation failed");
    }
    if(tick==25||tick==50){System.out.println("ORIGINS_POPULATION_TEMPERAMENT_TICK "+kind+" tick="+tick+" dist="+e.method_5858(p)+" health="+e.method_6032()+" currentTarget="+(e.method_18868().method_18904(class_4140.field_22355).orElse(null)==p)+" activity="+e.method_18868().method_24538()+" age="+e.field_6012+" worldTick="+w.method_8510()+" noAI="+e.method_5987());}
    if(tick==65){gate.set(false);first[0]=p.method_6032();}
    CorrectedPopulationTemperament.tick(e);
    var target=e.method_18868().method_18904(class_4140.field_22355).orElse(null);
    if(target==p)armed[0]=true;
    if(p.method_6032()<before[0]&&firstLoss[0]<0)firstLoss[0]=tick;
    if(kind==CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE&&tick<21)c.method_46226(p.method_6032()==before[0],"attack before twenty continuous warning ticks");
    if(kind==CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE&&tick<12)c.method_46226(p.method_6032()==before[0]&&target==null,"attack before provocation");
    if(tick>=65)c.method_46226(target!=p&&p.method_6032()==first[0],"gate loss failed to prevent subsequent stock damage");
    if(tick==100){
      System.out.println("ORIGINS_POPULATION_TEMPERAMENT_LIFECYCLE "+kind+" nativeTargetObserved="+armed[0]+" mockHpBefore="+before[0]+" mockHpAfter="+p.method_6032()+" firstLossTick="+firstLoss[0]+" directDenied=true gateLossDenied=true");
      c.method_46226(armed[0]&&firstLoss[0]>=1&&firstLoss[0]<65&&p.method_6032()<before[0],"native stock melee not observed");
      CorrectedPopulationTemperament.retire(e);e.method_31472();w.method_8503().method_3760().method_14611(p);c.method_36036();
    }
   });}
 }
}
