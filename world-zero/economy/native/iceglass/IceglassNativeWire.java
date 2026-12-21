package origins.iceglass;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.UUID;

/** Bounded canonical private plan/save proof wire, never a transport or authority. */
final class IceglassNativeWire {
    static final int MAX=32768;
    static final String PLAN="origins/iceglass-native-plan/1",PROOF="origins/iceglass-native-save-proof/1";
    static final String CURRENT_PLAN="origins/iceglass-native-plan/2/current-shelf",CURRENT_PROOF="origins/iceglass-native-save-proof/2/current-shelf";
    private static void need(boolean b){if(!b)throw new IllegalArgumentException("invalid native private wire");}
    private static long number(String s,long min,long max){
        long n=Long.parseLong(s);need(Long.toString(n).equals(s)&&n>=min&&n<=max);return n;
    }
    private static UUID uuid(String v){var u=UUID.fromString(v);need(u.toString().equals(v)&&IceglassNativeRead.uuid(u));return u;}
    private static String hex(String s){need(IceglassNativeRead.hash(s));return s;}
    private static IceglassNativeRead.Cell cell(String line,String prefix,int i){
        var f=line.split("\t",-1);
        need(f.length>=3&&f[0].equals(prefix)&&f[1].equals(Integer.toString(i)));
        if(f.length==3){need(f[2].equals("-"));return null;}
        need(f.length==6||f.length==9);
        String digest=hex(f[2]);int count=(int)number(f[3],1,64);Integer material=f[4].equals("-")?null:(int)number(f[4],0,5);
        IceglassNativeRead.Pick pick=null;
        if(f.length==6){need(f[5].equals("-"));}
        else{
            need(material==null&&count==1);
            UUID owner=uuid(f[5]),serial=uuid(f[6]);int uses=(int)number(f[7],0,18);
            need(f[8].equals("mainhand")||f[8].equals("inventory"));
            need(digest.equals(IceglassNativeRead.digest(IceglassNativeRead.pickText(owner,serial,uses))));
            pick=new IceglassNativeRead.Pick(owner,serial,uses,f[8]);
        }
        if(material!=null)need(pick==null&&digest.equals(IceglassNativeRead.digest(IceglassNativeRead.materialText(material))));
        return new IceglassNativeRead.Cell(digest,count,material,pick);
    }
    static String slotsHash(IceglassNativeRead.Seat seat,int selected,long revision,List<IceglassNativeRead.Cell> cells){
        try{
            var q=new StringBuilder("[\"").append(seat.owner()).append("\",\"").append(seat.session()).append("\",\"")
                .append(seat.world()).append("\",").append(revision).append(',').append(selected).append(",[");
            for(int i=0;i<cells.size();i++){
                if(i>0)q.append(',');var c=cells.get(i);
                if(c==null)q.append("null");
                else q.append("[\"").append(c.unitDigest()).append("\",").append(c.count()).append(',')
                        .append(c.material()==null?"null":c.material()).append(']');
            }
            q.append("]]");
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(q.toString().getBytes(StandardCharsets.US_ASCII)));
        }catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }
    static IceglassNativeMutation.Plan decodePlan(byte[] raw){
        try{
            need(raw!=null&&raw.length>0&&raw.length<=MAX);
            for(byte b:raw)need(b>=0&&(b==9||b==10||b>=32&&b<=126));
            var lines=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            need(lines.length==84&&lines[83].isEmpty());
            var h=lines[0].split("\t",-1);boolean current=h.length==11&&h[0].equals(CURRENT_PLAN)&&h[10].equals(IceglassAdmission.CURRENT_GEOMETRY);need(current||(h.length==10&&h[0].equals(PLAN)));
            UUID nonce=uuid(h[1]),owner=uuid(h[2]),session=uuid(h[3]),world=uuid(h[4]);
            long tick=number(h[5],0,Long.MAX_VALUE),revision=number(h[6],0,Long.MAX_VALUE-1);
            int selected=(int)number(h[7],0,8);
            var before=new ArrayList<IceglassNativeRead.Cell>();var after=new ArrayList<IceglassNativeRead.Cell>();
            for(int i=0;i<41;i++){before.add(cell(lines[1+i],"B",i));after.add(cell(lines[42+i],"A",i));}
            var seat=new IceglassNativeRead.Seat(owner,session,world,tick,revision,current?IceglassAdmission.CURRENT_GEOMETRY:IceglassAdmission.GEOMETRY);
            String bh=hex(h[8]),ah=hex(h[9]);
            need(bh.equals(slotsHash(seat,selected,revision,before))&&ah.equals(slotsHash(seat,selected,revision+1,after)));
            var plan=new IceglassNativeMutation.Plan(nonce,seat,selected,bh,ah,before,after);
            return IceglassNativeMutation.valid(plan)?plan:null;
        }catch(RuntimeException invalid){return null;}
    }
    static String cellLine(String prefix,int i,IceglassNativeRead.Cell c){
        if(c==null)return prefix+"\t"+i+"\t-";
        String base=prefix+"\t"+i+"\t"+c.unitDigest()+"\t"+c.count()+"\t"+(c.material()==null?"-":c.material());
        var p=c.pick();return p==null?base+"\t-":base+"\t"+p.owner()+"\t"+p.serial()+"\t"+p.uses()+"\t"+p.hand();
    }
    static byte[] encodeProof(IceglassNativeMutation.Plan p,IceglassNativeMutation.DurableProof proof){
        if(!IceglassNativeMutation.matches(p,proof))return null;
        var s=p.beforeSeat();boolean current=s.geometry().equals(IceglassAdmission.CURRENT_GEOMETRY);var out=new StringBuilder(String.join("\t",current?CURRENT_PROOF:PROOF,p.nonce().toString(),s.owner().toString(),s.session().toString(),
            s.world().toString(),Long.toString(s.revision()+1),Integer.toString(p.selected()),p.beforeSha(),p.afterSha(),"same-file-forced",proof.fileSha()));if(current)out.append('\t').append(s.geometry());out.append('\n');
        for(int i=0;i<41;i++)out.append(cellLine("A",i,proof.record().cells().get(i))).append('\n');
        var raw=out.toString().getBytes(StandardCharsets.US_ASCII);return raw.length<=MAX?raw:null;
    }
}
