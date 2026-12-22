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
  private final Path jar;private final BasicFileAttributes attributes;private final Map<String,String> species;
  private Witness(Path jar,BasicFileAttributes a,Map<String,String> species){this.jar=jar;attributes=a;this.species=Map.copyOf(species);}
  public String jarSha(){return JAR;}public int sites(){return species.size();}
  public boolean matchesLoaded(CorrectedOrdinarySiteCatalog catalog){try{if(!species.equals(CorrectedNativeSpeciesJarWitness.species(catalog))||species.size()!=40)return false;for(var c:classes())if(!jar.equals(source(c).toRealPath()))return false;return same(attributes,Files.readAttributes(jar,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS));}catch(Exception|LinkageError denied){return false;}}
 }
 public static Witness reviewOffThread(Thread nativeThread,CorrectedOrdinarySiteCatalog catalog){
  if(nativeThread==null||Thread.currentThread()==nativeThread)return null;try{var rows=species(catalog);if(rows.size()!=40)return null;Path path=source(PokemonProperties.class).toRealPath();for(var c:classes())if(!path.equals(source(c).toRealPath()))return null;
   var before=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.isRegularFile()||before.fileKey()==null||before.size()<1)return null;var digest=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(path),digest)){in.transferTo(OutputStream.nullOutputStream());}if(!JAR.equals(HexFormat.of().formatHex(digest.digest())))return null;
   try(var zip=new java.util.zip.ZipFile(path.toFile())){for(var slot:catalog.slots()){var s=catalog.site(slot);String id=s.species().substring("cobblemon:".length());var entries=zip.stream().filter(e->e.getName().startsWith("data/cobblemon/species/generation")&&e.getName().endsWith("/"+id+".json")).toList();if(entries.size()!=1)return null;try(var in=zip.getInputStream(entries.getFirst())){if(!CorrectedOrdinarySiteCatalog.sha(in.readAllBytes()).equals(s.nativeSpeciesSha()))return null;}}}
   var after=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!same(before,after))return null;var w=new Witness(path,after,rows);return w.matchesLoaded(catalog)?w:null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
