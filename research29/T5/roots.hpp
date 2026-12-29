#pragma once
#include "range.hpp"
#include <cmath>
Z rootFloor(Z v){
    if(v<=0)return 0;
    W n=W(N)*v;
    Z u=std::sqrt(double(n));
    while(W(u)*u>n)--u;
    while(W(u+1)*(u+1)<=n)++u;
    return u;
}
// Enclose sqrt on the nonnegative part only. Pre-check if an
// empty input domain has to be distinguished from the value 0.
I rt(I x){return {rootFloor(x.l),rootFloor(x.h)+1};}
I lower(I x,I y){return {min(x.l,y.l),min(x.h,y.h)};}
I upper(I x,I y){return {max(x.l,y.l),max(x.h,y.h)};}
I unit(I x){return {max(Z(0),x.l),min(N,x.h)};}
I point(Z v){return {v,v};}
const I root2=rt(2),root3=rt(3),third=reciprocal(3);
