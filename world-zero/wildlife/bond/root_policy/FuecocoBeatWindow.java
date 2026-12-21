package origins.partybond.root;
/** OFF one Beat per distinct actual successful cast. Repetition/cap never refreshes expiry. */
final class FuecocoBeatWindow{
 enum Move{SYLLABLE,ARC,REST}
 private int count,until;private Move prior;
 void clear(){count=0;until=0;prior=null;}
 int advance(int t){if(t<0||t>Integer.MAX_VALUE-140){clear();return 0;}if(t>=until)count=0;return count;}
 int gain(Move m,int t){advance(t);if(m==null||m==prior)return count;prior=m;if(count<2){count++;until=t+140;}return count;}
 int consume(int t){int n=advance(t);count=0;until=0;return n;}
}
