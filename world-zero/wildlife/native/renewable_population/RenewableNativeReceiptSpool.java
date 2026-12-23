package origins.nativeproof;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.Set;
import javax.crypto.SecretKey;
import static java.nio.file.StandardOpenOption.*;

/** Private one-shot receipt transport. Never observes a battle, authorizes admission,
 * pays loot, creates a mailbox entitlement, or acknowledges native inventory. */
public final class RenewableNativeReceiptSpool {
    private RenewableNativeReceiptSpool(){}
    private static String json(java.util.Map<String,Object> values){
        var out=new java.util.StringJoiner(",","{","}");
        for(var e:new java.util.TreeMap<>(values).entrySet()){
            if(!e.getKey().matches("[A-Za-z0-9_]{1,50}"))throw new IllegalArgumentException("noncanonical receipt key");
            Object v=e.getValue();String q;
            if(v instanceof Long||v instanceof Integer)q=v.toString();
            else if(v instanceof String x&&x.matches("[A-Za-z0-9_:/.-]{1,150}"))q="\""+x+"\"";
            else throw new IllegalArgumentException("noncanonical receipt value");
            out.add("\""+e.getKey()+"\":"+q);
        }
        return out.toString();
    }
    private static String envelope(String kind,java.util.Map<String,Object> scope,java.util.Map<String,Object> fields,byte[] seal){
        return "{\"fields\":"+json(fields)+",\"kind\":\""+kind+"\",\"scope\":"+json(scope)+",\"seal\":\""+
            java.util.HexFormat.of().formatHex(seal)+"\"}\n";
    }
    private static void publish(Path base,boolean reviewed,String kind,java.util.Map<String,Object> scope,java.util.Map<String,Object> fields,byte[] seal)throws IOException{
        if(!reviewed)throw new IllegalStateException("independently reviewed receipt transport required");
        var parts=new String(seal,java.nio.charset.StandardCharsets.US_ASCII).split("\\t");
        int at=kind.equals("NATIVE_SAVE_FLUSH")?1:2;
        if(parts.length<=at||!parts[at].matches("[a-f0-9]{64}"))throw new IOException("invalid exact receipt serial");
        publishExact(base,parts[at],envelope(kind,scope,fields,seal).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
    }
    public static void publishStart(Path base,RenewableNativeBattleBridge.Started token,SecretKey key,boolean reviewed)throws IOException,GeneralSecurityException{
        if(!reviewed||token==null)throw new IllegalStateException("exact private native start token required");
        publish(base,reviewed,"ACTUAL_NATIVE_BATTLE_ACCEPTED",token.receiptScope(),token.receiptFields(),RenewableBattleReceiptSeal.sealStart(token,key));
    }
    public static void publishTerminal(Path base,RenewableNativeBattleBridge.Terminal token,SecretKey key,boolean reviewed)throws IOException,GeneralSecurityException{
        if(!reviewed||token==null)throw new IllegalStateException("exact private native terminal token required");
        publish(base,reviewed,"EXACT_NATIVE_TERMINAL",token.receiptScope(),token.receiptFields(),RenewableBattleReceiptSeal.sealTerminal(token,key));
    }
    public static void publishSurvived(Path base,RenewableNativeBattleBridge.Survived token,SecretKey key,boolean reviewed)throws IOException,GeneralSecurityException{
        if(!reviewed||token==null)throw new IllegalStateException("exact private native surviving token required");
        publish(base,reviewed,"NATIVE_ORIGINAL_STILL_ALIVE_IDLE",token.receiptScope(),token.receiptFields(),RenewableBattleReceiptSeal.sealSurvived(token,key));
    }
    public static void publishFlush(Path base,RenewableNativeSaveBoundary.FlushToken token,SecretKey key,boolean reviewed)throws IOException,GeneralSecurityException{
        if(!reviewed||token==null)throw new IllegalStateException("exact private native flush token required");
        publish(base,reviewed,"NATIVE_SAVE_FLUSH",token.receiptScope(),token.receiptFields(),RenewableNativeSaveBoundary.seal(token,key));
    }
    // Byte publication, not authority. The Python reader independently authenticates the
    // event and consumed marker. This private transport primitive is exercised with
    // inert test bytes, never with manufactured observations or signatures.
    static void publishExact(Path base,String serial,byte[] raw)throws IOException{
        publishBounded(base,serial,raw,4096);
    }
    /** Separate reviewed V2 source envelope includes signed paid Ball plus
     * regional evidence; old 4096-byte ordinary bounds stay unchanged. */
    static void publishModeV2Exact(Path base,String serial,byte[] raw)throws IOException{
        publishBounded(base,serial,raw,8192);
    }
    /** Distinct bounded guardian terminal source (up to 2048 native contribution rows). */
    static void publishCorrectedGuardianExact(Path base,String serial,byte[] raw)throws IOException{publishBounded(base,serial,raw,262400);}
    private static void publishBounded(Path base,String serial,byte[] raw,int limit)throws IOException{
        if(serial==null||!serial.matches("[a-f0-9]{64}")||raw==null||raw.length<1||raw.length>limit)throw new IOException("invalid retained receipt size");
        var exact=raw.clone();
        if(base==null||!base.isAbsolute()||!base.equals(base.toRealPath()))throw new IOException("canonical private receipt directory required");
        var d=attributes(base);
        if(!d.isDirectory()||d.fileKey()==null||!d.permissions().equals(PosixFilePermissions.fromString("rwx------")))
            throw new IOException("unsafe private receipt directory");
        Path destination=base.resolve(serial+".receipt");
        try(var parent=FileChannel.open(base,READ,LinkOption.NOFOLLOW_LINKS)){
            stable(base,d);
            // A forced temporary file is invisible to receipt consumers until a
            // no-clobber link publishes it under the single fixed final name.
            Path temp=Files.createTempFile(base,".origins-receipt-work-",".tmp",
                    PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            var temporary=attributes(temp);
            try{
                verifyFile(temporary,d);
                try(var writer=FileChannel.open(temp,Set.of(WRITE,LinkOption.NOFOLLOW_LINKS))){
                    var buf=ByteBuffer.wrap(exact);
                    while(buf.hasRemaining())writer.write(buf);
                    writer.force(true);
                }
                stable(base,d);
                if(!temporary.fileKey().equals(attributes(temp).fileKey()))throw new IOException("temporary receipt replaced");
                try{Files.createLink(destination,temp);}
                catch(FileAlreadyExistsException existing){/* exact retry only, verify existing below */}
                stable(base,d);
                verifyExact(base,d,destination,exact);
                parent.force(true);
                stable(base,d);
                verifyExact(base,d,destination,exact);
            }finally{
                // Never remove the fixed receipt or some replacement path.
                stable(base,d);
                if(!temporary.fileKey().equals(attributes(temp).fileKey()))throw new IOException("temporary receipt replaced");
                Files.delete(temp);
                parent.force(true);
            }
        }
    }
    private static PosixFileAttributes attributes(Path p)throws IOException{
        return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
    }
    private static void stable(Path base,PosixFileAttributes before)throws IOException{
        var now=attributes(base);
        if(!base.equals(base.toRealPath())||!now.isDirectory()||!before.fileKey().equals(now.fileKey())
            ||!before.owner().equals(now.owner())||!before.permissions().equals(now.permissions()))
            throw new IOException("retained receipt directory changed");
    }
    private static void verifyFile(PosixFileAttributes a,PosixFileAttributes d)throws IOException{
        if(!a.isRegularFile()||a.fileKey()==null||!a.owner().equals(d.owner())
            ||!a.permissions().equals(PosixFilePermissions.fromString("rw-------")))
            throw new IOException("unsafe retained receipt file");
    }
    private static void verifyExact(Path base,PosixFileAttributes d,Path p,byte[] expected)throws IOException{
        var a=attributes(p);verifyFile(a,d);
        if(a.size()!=expected.length)throw new IOException("different fixed receipt");
        try(var reader=FileChannel.open(p,READ,LinkOption.NOFOLLOW_LINKS)){
            var buffer=ByteBuffer.allocate(expected.length+1);
            while(buffer.hasRemaining()&&reader.read(buffer)!=-1){}
            if(buffer.position()!=expected.length||!MessageDigest.isEqual(expected,java.util.Arrays.copyOf(buffer.array(),buffer.position())))
                throw new IOException("different fixed receipt");
            var b=attributes(p);verifyFile(b,d);
            if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime()))
                throw new IOException("fixed receipt changed");
        }
        stable(base,d);
    }
}
