package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.OutputStream;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.*;
import java.util.*;
/** Actual native species JAR preflight. Heavy native JAR/hash/species JSON
 * reads are worker-only. Native arm validates immutable review against
 * actual loaded class source and stable file metadata, never rehashes JAR. */
public final class CorrectedNativeSpeciesJarWitness{
 private static final String JAR="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
 private CorrectedNativeSpeciesJarWitness(){}
 private static List<Class<?>> classes(){return List.of(PokemonProperties.class,PokemonEntity.class,Pokemon.class,PokemonSpecies.class);}
 private static Path source(Class<?> c)throws Exception{return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();}
 private static Map<String,String> species(CorrectedOrdinarySiteCatalog c){if(c==null||c.slots().size()!=40)return Map.of();var out=new TreeMap<String,String>();for(var slot:c.slots()){var s=c.site(slot);if(s==null||!FiftyRegionalAdmission.digest(s.nativeSpeciesSha()))return Map.of();out.put(slot,s.species()+":"+s.nativeSpeciesSha());}return Map.copyOf(out);}
 private static boolean same(BasicFileAttributes a,BasicFileAttributes b){return a!=null&&b!=null&&a.isRegularFile()&&b.isRegularFile()&&a.fileKey()!=null&&a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime());}
 public static final class Witness{
  private final Path jar,lexical;private final BasicFileAttributes attributes;private final Map<String,String> species;private final Thread nativeThread;private volatile long checked;private volatile boolean invalid;
  private Witness(Path jar,Path lexical,BasicFileAttributes a,Map<String,String> species,Thread nativeThread){this.jar=jar;this.lexical=lexical;attributes=a;this.species=Map.copyOf(species);this.nativeThread=nativeThread;checked=System.nanoTime();}
  public String jarSha(){return JAR;}public int sites(){return species.size();}
  /** Only worker performs actual file identity observation; game thread uses
   * immutable lexical class origin and a bounded freshness witness. */
  public boolean refreshOffThread(){if(Thread.currentThread()==nativeThread||invalid)return false;try{for(var c:classes())if(!lexical.equals(source(c))||!jar.equals(source(c).toRealPath())){invalid=true;return false;}if(!same(attributes,Files.readAttributes(jar,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS))){invalid=true;return false;}checked=System.nanoTime();return true;}catch(Exception|LinkageError denied){invalid=true;return false;}}
  public boolean matchesLoaded(CorrectedOrdinarySiteCatalog catalog){try{long age=System.nanoTime()-checked;if(invalid||age<0||age>30_000_000_000L||!species.equals(CorrectedNativeSpeciesJarWitness.species(catalog))||species.size()!=40)return false;for(var c:classes())if(!lexical.equals(source(c)))return false;return true;}catch(Exception|LinkageError denied){return false;}}
 }
 public static Witness reviewOffThread(Thread nativeThread,CorrectedOrdinarySiteCatalog catalog){
  if(nativeThread==null||Thread.currentThread()==nativeThread)return null;try{var rows=species(catalog);if(rows.size()!=40)return null;Path lexical=source(PokemonProperties.class),path=lexical.toRealPath();for(var c:classes())if(!lexical.equals(source(c))||!path.equals(source(c).toRealPath()))return null;
   var before=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.isRegularFile()||before.fileKey()==null||before.size()<1)return null;var digest=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(path),digest)){in.transferTo(OutputStream.nullOutputStream());}if(!JAR.equals(HexFormat.of().formatHex(digest.digest())))return null;
   try(var zip=new java.util.zip.ZipFile(path.toFile())){for(var slot:catalog.slots()){var s=catalog.site(slot);String id=s.species().substring("cobblemon:".length());var entries=zip.stream().filter(e->e.getName().startsWith("data/cobblemon/species/generation")&&e.getName().endsWith("/"+id+".json")).toList();if(entries.size()!=1)return null;try(var in=zip.getInputStream(entries.getFirst())){if(!CorrectedOrdinarySiteCatalog.sha(in.readAllBytes()).equals(s.nativeSpeciesSha()))return null;}}}
   var after=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!same(before,after))return null;var w=new Witness(path,lexical,after,rows,nativeThread);return w.matchesLoaded(catalog)?w:null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
