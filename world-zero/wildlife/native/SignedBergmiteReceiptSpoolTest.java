package origins.nativeproof;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.Arrays;
import java.util.concurrent.TimeUnit;

/** No real receipt or authority. Tests exact private transport and process restart. */
public final class SignedBergmiteReceiptSpoolTest {
    private static int checks;
    private static void need(boolean x){checks++;if(!x)throw new AssertionError("check "+checks);}
    private static void refuse(Path p,byte[] b)throws IOException{
        try{SignedBergmiteReceiptSpool.publishExact(p,b);throw new AssertionError("unexpected publish");}
        catch(IOException expected){checks++;}
    }
    public static void main(String[] args)throws Exception{
        if(args.length==3&&args[0].equals("fixture-only")){
            // Cross-language test only: transport synthetic fixture bytes without
            // granting evidence or using the production signed observer.
            SignedBergmiteReceiptSpool.publishExact(Path.of(args[1]),Files.readAllBytes(Path.of(args[2])));
            return;
        }
        var root=Files.createTempDirectory("origins-signed-receipt-test-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        byte[] inert="transport-only-not-signed".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
        try{
            try{SignedBergmiteReceiptSpool.publishPrivate(root,null,null,null,false);throw new AssertionError("OFF open");}
            catch(IllegalStateException expected){checks++;}
            try{SignedBergmiteReceiptSpool.publishPrivate(root,null,null,null,true);throw new AssertionError("manufactured proof");}
            catch(IllegalStateException expected){checks++;}
            try{SignedBergmiteReceiptSpool.publishCommercialMapPrivate(root,null,null,null,true);throw new AssertionError("manufactured V5 proof");}
            catch(IllegalStateException expected){checks++;}
            var finalPath=root.resolve(SignedBergmiteReceiptSpool.NAME);
            need(!Files.exists(finalPath));
            refuse(root,new byte[0]);refuse(root,new byte[1001]);
            var tmp=Files.createTempFile(root,".origins-receipt-work-",".tmp",
                  PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            Files.write(tmp,new byte[]{1,2,3});
            // Old crash remnants are not the fixed name and cannot be selected.
            SignedBergmiteReceiptSpool.publishExact(root,inert);
            need(Arrays.equals(Files.readAllBytes(finalPath),inert));
            need(Arrays.equals(Files.readAllBytes(tmp),new byte[]{1,2,3}));
            var key=Files.readAttributes(finalPath,java.nio.file.attribute.BasicFileAttributes.class).fileKey();
            var fixture=Files.createTempFile(root,"fixture-",".bytes");
            Files.write(fixture,inert);
            var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                "-cp",System.getProperty("java.class.path"),SignedBergmiteReceiptSpoolTest.class.getName(),
                "fixture-only",root.toString(),fixture.toString()).inheritIO().start();
            need(child.waitFor(10,TimeUnit.SECONDS)&&child.exitValue()==0);
            need(key.equals(Files.readAttributes(finalPath,java.nio.file.attribute.BasicFileAttributes.class).fileKey()));
            refuse(root,new byte[]{4,5,6});need(Arrays.equals(Files.readAllBytes(finalPath),inert));
            Files.setPosixFilePermissions(finalPath,PosixFilePermissions.fromString("rw-r--r--"));refuse(root,inert);
            Files.setPosixFilePermissions(finalPath,PosixFilePermissions.fromString("rw-------"));
            Files.delete(finalPath);Files.createSymbolicLink(finalPath,fixture);refuse(root,inert);
            need(Files.isSymbolicLink(finalPath)&&Arrays.equals(Files.readAllBytes(fixture),inert));
            Files.delete(finalPath);
            Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwxr-xr-x"));refuse(root,inert);
            Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
            need(!Files.exists(finalPath));
        }finally{
            try(var paths=Files.walk(root)){
                for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);
            }
        }
        System.out.println(checks+" private fixed receipt transport, no-clobber and process-retry checks passed");
    }
}
