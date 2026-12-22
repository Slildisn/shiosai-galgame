package s.app;
import android.app.Activity;import android.os.Bundle;import android.webkit.*;
public class M extends Activity{
 WebView w;
 protected void onCreate(Bundle b){super.onCreate(b);w=new WebView(this);WebSettings s=w.getSettings();
  s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setMediaPlaybackRequiresUserGesture(false);s.setTextZoom(100);
  setContentView(w);w.loadUrl("file:///android_asset/index.html");}
 protected void onPause(){super.onPause();w.onPause();}
 protected void onResume(){super.onResume();w.onResume();}
 public void onBackPressed(){w.evaluateJavascript("if(document.getElementById('ov').style.display=='flex'){0}else{menu();1}",new ValueCallback<String>(){public void onReceiveValue(String v){if(!"1".equals(v))moveTaskToBack(true);}});}
}
