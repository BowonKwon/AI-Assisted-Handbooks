from law import *; import collections
D=articles(); print("조문",len(D),collections.Counter(NAMES[y] for _,y in D)); w=sorted(len(t.split()) for t,_ in D); print("어절 수 중앙값",w[len(w)//2],"90%",w[int(.9*len(w))],"최대",w[-1])
S=["특허발명의 보호범위는 청구범위에 적혀 있는 사항에 의하여 정하여진다.","손해배상액을 산정할 수 없다.","The patentee shall prove infringement."]
for n in ("bert-base-uncased","bert-base-multilingual-uncased","kykim/bert-kor-base","monologg/koelectra-small-v3-discriminator"):
    t=tok(n); print("\n##",n,"어휘",t.vocab_size)
    for s in S: a=t.tokenize(s); print(len(a)," ".join(a))
    L=[t.tokenize(x) for x,_ in D[::5]]; tot=sum(map(len,L)); unk=sum(k==t.unk_token for a in L for k in a); print("조문",len(L),"개: 어절당 조각",round(tot/sum(len(x.split()) for x,_ in D[::5]),2),"모르는 조각",f"{unk/tot:.2%}")
    print("번호",t.convert_tokens_to_ids(t.tokenize(S[1])))
a,b=tok("kykim/bert-kor-base"),tok("monologg/koelectra-small-v3-discriminator")
i=a(S[1],add_special_tokens=False)["input_ids"]; print("kykim 번호를 koelectra 로 되돌리면:",b.decode(i))
