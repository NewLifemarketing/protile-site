(function(){
  var t=document.querySelector('.menu-toggle'),n=document.querySelector('.nav');
  if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o)});}
  document.querySelectorAll('.has-drop>button').forEach(function(b){
    b.addEventListener('click',function(e){
      var li=b.parentElement,o=li.classList.toggle('open');b.setAttribute('aria-expanded',o);
      document.querySelectorAll('.has-drop.open').forEach(function(x){if(x!==li){x.classList.remove('open')}});
      e.stopPropagation();
    });
  });
  document.addEventListener('click',function(e){if(!e.target.closest('.has-drop')){document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open')})}});
  var y=document.getElementById('yr');if(y){y.textContent=new Date().getFullYear()}

})();
