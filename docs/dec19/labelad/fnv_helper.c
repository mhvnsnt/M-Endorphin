#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
int main(int argc,char**argv){
 for(int i=1;i<argc;i++){int m=atoi(argv[i]);
  for(int side=0;side<2;side++) for(int n=0;n<1000;n++){
   char buf[32]; snprintf(buf,sizeof buf,"%05d%c%03d",m,side?'b':'a',n);
   uint64_t h=14695981039346656037ULL;
   for(char*p=buf;*p;p++){h^=(unsigned char)*p;h*=1099511628211ULL;}
   printf("%016llx %s\n",(unsigned long long)h,buf);
  }} return 0;}
