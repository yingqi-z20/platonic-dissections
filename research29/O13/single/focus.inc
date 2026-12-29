   int d_child=5,c_child=168,n_child=4600,depth_child=54,budget_child=120,allow=4,attempts=0;
   bool polish(const Grammar&t,Cone &cone){
      if(basecone||attempts>=allow)return true;
      ++attempts;
      cone.shrink();
      vector<int> ids{0};
      vector<Grammar>ts{t};
      vector<Cap> c; c.emplace_back(*this,t);
      Bucket child(b,d_child,c_child,n_child,k,high,ids,c,ts,ids,&cone);
      bool f=child.test(t,depth_child,budget_child,0);
      if(reports)cerr<<"ref "<<attempts<<" "<<cone.k<<" "<<cone.rays.size()<<" "<<child.node.size()<<" "<<child.inc.size()<<" "<<child.forms.size()<<" "<<child.work<<" "<<f<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
      return f;
   }
