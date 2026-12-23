package origins.wilddrops;
import java.util.*;
import net.minecraft.*;
final class CorrectedDropCustodyTest{
 static int n;static void must(boolean v){n++;if(!v)throw new AssertionError("drop custody "+n);}
 static class_2487 root(UUID owner,class_2487 map){var r=new class_2487();r.method_25927("UUID",owner);r.method_10566("fabric:attachments",map);return r;}
 public static void main(String[] args){
  class_155.method_36208();class_2966.method_12851();
  var owner=new UUID(0,1);var a=new class_2487();var b=new class_2487();
  a.method_10544("paid",1L<<34);a.method_10582("gear","owner title");
  b.method_10582("gear","owner title");b.method_10544("paid",1L<<34);
  must(CorrectedDropCustody.digest(a).equals(CorrectedDropCustody.digest(b)));
  b.method_10566(CorrectedDropReceipt.ID,new class_2487());
  must(CorrectedDropCustody.saved(root(owner,b),owner).equals(CorrectedDropCustody.digest(a)));
  b.method_10569("paid",1);must(!CorrectedDropCustody.saved(root(owner,b),owner).equals(CorrectedDropCustody.digest(a)));
  a.method_10569("paid",1);must(CorrectedDropCustody.saved(root(owner,b),owner).equals(CorrectedDropCustody.digest(a)));
  b.method_10567("paid",(byte)1);must(!CorrectedDropCustody.saved(root(owner,b),owner).equals(CorrectedDropCustody.digest(a)));
  b.method_10569("paid",1);var x=new class_2499();x.add(class_2519.method_23256("A"));x.add(class_2519.method_23256("B"));b.method_10566("ordered",x);var y=new class_2499();y.add(class_2519.method_23256("B"));y.add(class_2519.method_23256("A"));a.method_10566("ordered",y);must(!CorrectedDropCustody.saved(root(owner,b),owner).equals(CorrectedDropCustody.digest(a)));
  must(CorrectedDropCustody.saved(root(owner,b),new UUID(0,2))==null);
  System.out.println("PASS "+n+" exact typed sorted persistent-custody hashing, DROP marker ignored only, order/type/owner mutations refused; detached only");
 }
}
