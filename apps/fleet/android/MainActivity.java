package sk.nexusfleet.mobile;
import android.app.*;
import android.content.*;
import android.net.Uri;
import android.os.*;
import android.print.PrintManager;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;

public final class MainActivity extends Activity {
 private static final String HOME="https://appassets.androidplatform.net/index.html";
 private WebView web;
 private ValueCallback<Uri[]> chooser;
 private String pending;
 private void toast(String msg){Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  FrameLayout root=new FrameLayout(this);
  web=new WebView(this);
  root.addView(web,new FrameLayout.LayoutParams(-1,-1));
  if(Build.VERSION.SDK_INT>=35) root.setOnApplyWindowInsetsListener((view,insets)->{
    android.graphics.Insets pad=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
    view.setPadding(pad.left,pad.top,pad.right,pad.bottom);return WindowInsets.CONSUMED;
  });
  setContentView(root);
  WebSettings s=web.getSettings();
  s.setDomStorageEnabled(true);s.setJavaScriptEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(true);
  s.setBlockNetworkLoads(false);s.setSupportMultipleWindows(false);
  web.setWebViewClient(new WebViewClient(){
    @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest req){
      if(!req.isForMainFrame()&&"https".equals(req.getUrl().getScheme())&&"naadnjlgfxstbkordwij.supabase.co".equals(req.getUrl().getHost()))return null;
      if(HOME.equals(req.getUrl().toString())&&req.isForMainFrame()){
       try{
         return new WebResourceResponse("text/html","UTF-8",200,"OK",
              Collections.singletonMap("Cache-Control","no-store"),getAssets().open("index.html"));
       }catch(IOException ex){
         return new WebResourceResponse("text/plain","UTF-8",200,"OK",Collections.emptyMap(),
            new ByteArrayInputStream("NEXUS FLEET – chýba súbor rozhrania. Znova nainštaluj APK bez odinštalovania.".getBytes(StandardCharsets.UTF_8)));
       }
      }
      return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
    }
    @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){
      Uri uri=req.getUrl();
      if(HOME.equals(uri.toString()))return false;
      if(req.isForMainFrame()&&req.hasGesture()&&"https".equals(uri.getScheme())){
        try{startActivity(new Intent(Intent.ACTION_VIEW,uri).addCategory(Intent.CATEGORY_BROWSABLE));}
        catch(Exception ex){toast("Dokument sa nepodarilo otvoriť.");}
      }
      return true;
    }
  });
  web.setWebChromeClient(new WebChromeClient(){
    @Override public boolean onShowFileChooser(WebView view,ValueCallback<Uri[]> callback,FileChooserParams params){
      if(chooser!=null)chooser.onReceiveValue(null);
      chooser=callback;
      try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"),1);}
      catch(Exception e){chooser=null;callback.onReceiveValue(null);toast("Výber súborov nie je dostupný.");}
      return true;
    }
  });
  web.addJavascriptInterface(new Files(),"FleetNative");
  // The main frame must use the exact URL served by shouldInterceptRequest.
  // Never send the offline entry point through an intermediate data: URL.
  web.loadUrl(HOME);
 }
 public final class Files {
  @JavascriptInterface public void exportData(String json){
    runOnUiThread(()->{
      if(pending!=null||isFinishing()||!HOME.equals(web.getUrl()))return;
      pending=json;
      String name="NexusFleet-"+new SimpleDateFormat("yyyyMMdd-HHmmss",Locale.ROOT).format(new Date())+".json";
      try{startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json").putExtra(Intent.EXTRA_TITLE,name),2);}
      catch(Exception e){pending=null;toast("Uloženie zálohy nie je dostupné.");}
    });
  }
  @JavascriptInterface public void printPlan(){
    runOnUiThread(()->{try{
      PrintManager manager=(PrintManager)getSystemService(PRINT_SERVICE);
      manager.print("NEXUS FLEET",web.createPrintDocumentAdapter("NEXUS FLEET"),null);
    }catch(Exception e){toast("Tlač nie je dostupná.");}});
  }
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);
  Uri uri=result==RESULT_OK&&data!=null?data.getData():null;
  if(uri!=null&&!"content".equals(uri.getScheme()))uri=null;
  if(request==1&&chooser!=null){
    ValueCallback<Uri[]> cb=chooser;chooser=null;cb.onReceiveValue(uri==null?null:new Uri[]{uri});
  }else if(request==2){
    final String json=pending;pending=null;
    if(uri==null)return;
    if(json==null){toast("Zálohu treba zopakovať.");return;}
    final Uri dest=uri;
    new Thread(()->{
      try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){
        if(out==null)throw new IOException();
        out.write(json.getBytes(StandardCharsets.UTF_8));out.flush();
      }catch(Exception e){runOnUiThread(()->toast("Záloha nebola uložená."));return;}
      runOnUiThread(()->toast("Záloha bola uložená."));
    }).start();
  }
 }
 @Override public void onBackPressed(){
  web.evaluateJavascript("(function(){const d=document.querySelector('dialog[open]');if(d){if(confirm('Zavrieť bez uloženia?'))d.close();return true}return false})()",value->{if(!"true".equals(value))moveTaskToBack(true);});
 }
 @Override protected void onDestroy(){
  if(chooser!=null)chooser.onReceiveValue(null);
  web.removeJavascriptInterface("FleetNative");web.destroy();super.onDestroy();
 }
}
