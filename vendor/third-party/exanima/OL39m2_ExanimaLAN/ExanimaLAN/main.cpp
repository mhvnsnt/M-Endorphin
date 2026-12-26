#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <winsock2.h>
#include <ws2tcpip.h>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>
#include <mutex>
#include <thread>
#include <atomic>
#include "mh/include/MinHook.h"
#include "winmm_fwd.h"
#include "offs.h"
#include <intrin.h>
#include <cstdlib>
#include <cctype>
#pragma comment(lib, "ws2_32.lib")
typedef HWND(WINAPI* tFwA)(LPCSTR c, LPCSTR w);
tFwA oFwA = nullptr;
HWND WINAPI hkFwA(LPCSTR c, LPCSTR w) {
    return nullptr;
}
#pragma pack(push, 1)
struct Nps {
    uint32_t mgc = 0x45584C4E;
    uint32_t sq = 0;
    uint8_t isH = 0;
    uint8_t hasR = 0;
    v3 pos = { 0, 0, 0 };
    float ang = 0.0f;
    v3 mDv = { 0, 0, 0 };
    float mMg = 0.0f;
    v3 aDv = { 0, 0, 0 };
    v3 lDr = { 0, 0, 0 };
    v3 tDr = { 0, 0, 0 };
    float spd = 0.0f;
    int32_t cmS = 0;
    int32_t aPw = 0;
    uint8_t aFr = 0;
    float swP = 0.0f;
    float dH2 = 0.0f;
    float dH3 = 0.0f;
    uint8_t oKf = 0;
    uint32_t acF = 0, wSt = 0, iFl = 0;
    uint8_t cB1 = 0, cB2 = 0, cB3 = 0, cB3_ = 0, cB4 = 0, cB5 = 0, cMd = 0;
    int32_t aSt = 0, gSt = 0, aAc = 0, mMd = 0, swT = 0, mBs = 0;
    uint32_t aFl = 0;
    uint8_t bR1 = 0, bR2 = 0;
    float hp1 = 0.5f, hp2 = 1.0f, hp3 = 1.0f, skS = 1.0f;
    uint8_t isKo = 0;
    float rHp1 = 0.5f, rHp2 = 1.0f, rHp3 = 1.0f, rSkS = 1.0f;
    uint8_t rIsKo = 0;
};
struct LkHdr {
    uint64_t bld = 0;
    float hgt = 0, prp = 0, sz = 0, age = 0;
    float sl1 = 0, sl2 = 0, sl3 = 0, sl4 = 0;
    uint32_t skn = 0, dtl = 0, hcl = 0, hst = 0, fce = 0;
    uint32_t gnd = 0, ex1 = 0, cmp = 0, sd = 0, ex2 = 0;
    uint8_t mrp[40]{};
    char nm[32]{};
    int32_t itCnt = 0;
};
struct LkItHdr {
    uint32_t id = 0;
    uint32_t flg = 0;
    uint32_t recLen = 0;
};
struct Ncc {
    uint32_t mgc = 0x45584348; // EXCH
    uint32_t ver = 0;
    uint16_t tot = 0;
    uint16_t off = 0;
    uint16_t len = 0;
    uint8_t d[900]{};
};
struct Nca {
    uint32_t mgc = 0x45584341; // EXCA
    uint32_t ver = 0;
};
#pragma pack(pop)
struct RecDesc {
    const void* data;
    uint32_t sz1;
    uint32_t sz2;
    uint32_t unk;
};
uintptr_t gB = 0;
std::atomic<uintptr_t> rM{ 0 };
std::atomic<uintptr_t> rAi{ 0 };
std::atomic<bool> fRa{ false };
std::atomic<bool> fMr{ false };
std::atomic<bool> fPs{ false };
std::atomic<bool> nAct{ false };
std::atomic<bool> gHost{ false };
std::atomic<bool> iRun{ true };
std::atomic<uintptr_t> gLkM{ 0 };
std::mutex sMtx;
Nps loSt{};
Nps riSt{};
float gRh1 = 0.5f, gRh2 = 1.0f, gRh3 = 1.0f, gRsk = 1.0f;
uint8_t gRko = 0;
bool gHasR = false;
bool hLs = false;
bool hRs = false;
std::mutex chMtx;
std::vector<uint8_t> gMyLkBuf;
std::vector<uint8_t> gFrLkBuf;
std::vector<uint8_t> gRxTmp;
std::vector<uint8_t> gRxMsk;
uint32_t gMyLkVer = 0;
uint32_t gRxVer = 0;
uint16_t gRxTot = 0;
uint32_t gRemIds[2][64]{};
uint32_t gRemWepIds[2]{};
char gFn[32]{};
std::atomic<uint64_t> gLt{ 0 };
std::atomic<uint64_t> gLk{ 0 };
std::atomic<bool> gCapReq{ false };
struct GrCfg {
    bool on = false;
    int32_t race = -1;
    int64_t w0 = -1;
    int64_t w1 = -1;
    std::vector<uint32_t> its;
};
struct BkIt { uint32_t id, fl; };
std::mutex grMtx;
GrCfg gGr;
std::atomic<bool> gUiOk{ false };
std::thread gNt;
char gTgtIp[64]{};
static char* trm(char* s) {
    while (*s && (unsigned char)*s <= ' ') ++s;
    size_t n = strlen(s);
    while (n > 0 && (unsigned char)s[n - 1] <= ' ') s[--n] = '\0';
    return s;
}
void ldGr() {
    GrCfg cfg{};
    FILE* fp = nullptr;
    if (fopen_s(&fp, "gear.ini", "rb") != 0 || !fp) {
        if (fopen_s(&fp, "gear.ini", "wb") == 0 && fp) {
            fprintf(fp,
                "[Gear]\r\n"
                "enabled = 1\r\n"
                "; Put item IDs from items_dump.txt (Hex like 0xE or Dec). -1 keeps original.\r\n"
                "w0 = 0x2A1        ;Sword GS PA01       \r\n"
                "w1 = 0x7        ;Shield K16        \r\n"
                "helm = 0      \r\n"
                "chest = 0x1B4        ;PltArmour SetD\r\n"
                "race = 2     \r\n"
                "mail = 0      \r\n"
                "boots = 0     \r\n"
                "mask = 0x337        ;Theatre Mask 3\r\n"
                "coif = 0\r\n"
                "shoulders = 0\r\n"
                "shirt = 0\r\n"
                "arms = 0          \r\n"
                "gloves = 0        \r\n"
                "pants = 0\r\n"
                "legs = 0\r\n"
                "boots = 0\r\n"
                "cloak = 0\r\n"
                "belt = 0\r\n"
                "items =\r\n"
                "; Or comma list: items = 0x1, 0x4, 0x6, 0xA\r\n"
                "items = \r\n");
            fclose(fp);
        }
        std::lock_guard<std::mutex> lk(grMtx);
        gGr = std::move(cfg);
        return;
    }
    char ln[512]{};
    while (fgets(ln, sizeof(ln), fp)) {
        for (int i = 0; ln[i]; ++i) {
            if (ln[i] == ';' || ln[i] == '#') { ln[i] = '\0'; break; }
        }
        char* eq = strchr(ln, '=');
        if (!eq) continue;
        *eq = '\0';
        char* k = trm(ln);
        char* v = trm(eq + 1);
        for (int i = 0; k[i]; ++i) k[i] = (char)tolower((unsigned char)k[i]);
        if (!v[0]) continue;
        if (strcmp(k, "enabled") == 0) {
            cfg.on = (strtol(v, nullptr, 0) != 0);
        }
        else if (strcmp(k, "w0") == 0) {
            cfg.w0 = strtoll(v, nullptr, 0);
        }
        else if (strcmp(k, "w1") == 0) {
            cfg.w1 = strtoll(v, nullptr, 0);
        }
        else if (strcmp(k, "items") == 0 || strcmp(k, "extra") == 0) {
            char* p = v;
            while (*p) {
                while (*p && (*p == ',' || (unsigned char)*p <= ' ')) ++p;
                if (!*p) break;
                char* ep = nullptr;
                long long id = strtoll(p, &ep, 0);
                if (ep == p) break;
                if (id > 0 && id < 0x40000000LL && cfg.its.size() < 64) cfg.its.push_back((uint32_t)id);
                p = ep;
            }
        }
        else if (strcmp(k, "helm") == 0 || strcmp(k, "mask") == 0 || strcmp(k, "coif") == 0 ||
            strcmp(k, "chest") == 0 || strcmp(k, "mail") == 0 || strcmp(k, "shirt") == 0 ||
            strcmp(k, "shoulders") == 0 || strcmp(k, "arms") == 0 || strcmp(k, "gloves") == 0 ||
            strcmp(k, "gauntlets") == 0 || strcmp(k, "legs") == 0 || strcmp(k, "pants") == 0 ||
            strcmp(k, "boots") == 0 || strcmp(k, "under") == 0 || strcmp(k, "cape") == 0 ||
            strcmp(k, "cloak") == 0 || strcmp(k, "belt") == 0 || strcmp(k, "tabard") == 0) {
            long long id = strtoll(v, nullptr, 0);
            if (id > 0 && id < 0x40000000LL && cfg.its.size() < 64) cfg.its.push_back((uint32_t)id);
        }
        else if (strcmp(k, "helm") == 0 || strcmp(k, "chest") == 0 || strcmp(k, "mail") == 0 ||
            strcmp(k, "arms") == 0 || strcmp(k, "legs") == 0 || strcmp(k, "boots") == 0 ||
            strcmp(k, "gloves") == 0 || strcmp(k, "under") == 0 || strcmp(k, "cape") == 0) {
            unsigned long id = strtoul(v, nullptr, 0);
            if (id > 0 && cfg.its.size() < 64) cfg.its.push_back((uint32_t)id);
        }
        else if (strcmp(k, "race") == 0) {
            cfg.race = (int32_t)strtol(v, nullptr, 0);
        }
    }
    fclose(fp);
    std::lock_guard<std::mutex> lk(grMtx);
    gGr = std::move(cfg);
}
std::atomic<bool> gHasMyLk{ false };
std::atomic<bool> gHasFrLk{ false };
std::atomic<bool> gPeerAck{ false };
typedef void(__fastcall* tMt)(uintptr_t m);
typedef void(__fastcall* tMau)(uintptr_t a);
typedef void(__fastcall* tShp)(uintptr_t m, v3* d);
typedef void(__fastcall* tBex)(uintptr_t b);
typedef void(__fastcall* tKo)(uintptr_t m);
typedef void(__fastcall* tAct)(uintptr_t m, int32_t id, int32_t pw, uint8_t fr);
typedef uintptr_t(__fastcall* tWbp)(uintptr_t w);
typedef void(__fastcall* tUmt)(uintptr_t m, float a);
typedef void(__fastcall* tIstm)();
typedef void(__fastcall* tSwr)(uintptr_t stm, const void* buf, uint32_t len);
typedef uintptr_t(__fastcall* tNsg)();
typedef void(__fastcall* tSrw)(uintptr_t sg, uintptr_t stm);
typedef uint8_t(__fastcall* tSrr)(uintptr_t sg, uintptr_t stm);
typedef uintptr_t(__fastcall* tSpc)(uintptr_t sg, uintptr_t pos);
typedef uintptr_t(__fastcall* tSp1)(int32_t r, int32_t s, uintptr_t pos);
typedef uintptr_t(__fastcall* tSp2)(int32_t a, int32_t b, uintptr_t pos);
typedef void(__fastcall* tAddIt)(uintptr_t sg, uint32_t id, uint32_t flg);
tAddIt fnAddIt = nullptr;
typedef uint32_t(__fastcall* tAllocId)(uintptr_t tbl);
typedef int32_t(__fastcall* tFindIdx)(uintptr_t tbl, uint32_t rawId);
typedef uint8_t(__fastcall* tFindOrIns)(uintptr_t tbl, uint32_t rawId, int32_t* outIdx);
typedef uint8_t(__fastcall* tSetRec)(uintptr_t tbl, int32_t idx, const RecDesc* desc);
typedef uint8_t(__fastcall* tGetRec)(uintptr_t tbl, int32_t idx, RecDesc* outDesc);
tAllocId fnAllocId = nullptr;
tFindIdx fnFindIdx = nullptr;
tFindOrIns fnFindOrIns = nullptr;
tSetRec fnSetRec = nullptr;
tGetRec fnGetRec = nullptr;
tMt oMt = nullptr;
tMau oMau = nullptr;
tUmt oUmt = nullptr;
tSp1 oSp1 = nullptr;
tSp2 oSp2 = nullptr;
tShp fnShp = nullptr;
tBex fnBex = nullptr;
tKo fnKo = nullptr;
tKo oKo = nullptr;
std::atomic<float> gD2{ 0.0f }, gD3{ 0.0f };
std::atomic<uint8_t> gOk{ 0 };
float gA2 = 0.0f, gA3 = 0.0f, gP2 = 0.0f, gP3 = 0.0f;
bool gHp = false;
uint8_t gPOk = 0;
tAct fnAct = nullptr;
tAct oAct = nullptr;
std::atomic<int32_t> gPw{ 0 };
std::atomic<int32_t> gAid{ 0 };
std::atomic<uint8_t> gFr{ 0 };
tWbp fnWbp = nullptr;
tIstm fnIstm = nullptr;
tSwr fnSwr = nullptr;
tNsg fnNsg = nullptr;
tSrw fnSrw = nullptr;
tSrr fnSrr = nullptr;
tSpc fnSpc = nullptr;
typedef void(__fastcall* tUd)(uintptr_t rnd);
typedef void(__fastcall* tWc)(v3* out, const v3* in, const void* mat);
typedef void(__fastcall* tCs)(uintptr_t rnd, v3* outScr, const v3* camPos);
typedef void(__fastcall* tUm)(int32_t mode);
typedef void(__fastcall* tBf)(uintptr_t fnt);
typedef void(__fastcall* tSt)(uintptr_t obj);
typedef void(__fastcall* tSc)(uint8_t r, uint8_t g, uint8_t b, uint8_t a);
typedef int32_t(__fastcall* tTw)(const char* str, int64_t len, int32_t* maxW, uintptr_t fnt);
typedef void(__fastcall* tDt)(const char* str, int64_t len, int32_t x, int32_t y, int32_t wrapW, int32_t clipH, int32_t yPad, uint8_t centered);
tUd oUd = nullptr;
tWc fnWc = nullptr;
tCs fnCs = nullptr;
tUm fnUm = nullptr;
tBf fnBf = nullptr;
tSt fnSt = nullptr;
tSc fnSc = nullptr;
tTw fnTw = nullptr;
tDt fnDt = nullptr;
void gMn(char* out, size_t capSz) {
    const char* fls[2] = { gHost.load() ? "host_name.txt" : "client_name.txt", "exanima_name.txt" };
    for (int i = 0; i < 2; ++i) {
        FILE* fp = nullptr;
        if (fopen_s(&fp, fls[i], "rb") == 0 && fp) {
            size_t n = fread(out, 1, capSz - 1, fp);
            fclose(fp);
            out[n] = '\0';
            while (n > 0 && (out[n - 1] == '\n' || out[n - 1] == '\r' || out[n - 1] == ' ' || out[n - 1] == '\t')) {
                out[--n] = '\0';
            }
            if (n > 0) return;
        }
    }
    snprintf(out, capSz, gHost.load() ? "Player 1" : "Player 2");
}
bool wTs(uintptr_t rnd, const v3& wPos, float& sx, float& sy) {
    if (!rnd || !fnWc || !fnCs) return false;
    uintptr_t cam = *(uintptr_t*)(rnd + 0x1C0);
    if (!cam) return false;
    v3 cPos{};
    fnWc(&cPos, &wPos, (const void*)(cam + 0x40));
    if (cPos.z >= -1.0f) return false;
    v3 scr{};
    fnCs(rnd, &scr, &cPos);
    int32_t w = *(int32_t*)(rnd + 0x19C);
    int32_t h = *(int32_t*)(rnd + 0x1A0);
    if (scr.x < 0.0f || scr.x >(float)w || scr.y < 0.0f || scr.y >(float)h) return false;
    sx = scr.x;
    sy = scr.y;
    return true;
}
void dTg(uintptr_t rnd, const v3& hP, const char* txt, uint8_t r, uint8_t g, uint8_t b) {
    if (!txt || !txt[0]) return;
    float sx = 0.0f, sy = 0.0f;
    if (!wTs(rnd, hP, sx, sy)) return;
    uintptr_t fnt = *(uintptr_t*)(gB + o::fNp);
    uintptr_t uO = *(uintptr_t*)(gB + o::uSp);
    if (!fnt || !uO || !fnUm || !fnBf || !fnSt || !fnSc || !fnTw || !fnDt) return;
    int32_t len = (int32_t)strlen(txt);
    int32_t mW = 500;
    if (len >= 2) fnTw(txt, (int64_t)len, &mW, fnt);
    else mW = 12;
    fnUm(2);
    *(uintptr_t*)(gB + o::cFp) = fnt;
    fnBf(fnt);
    fnSt(uO + 0xE8);
    int32_t x = (int32_t)sx - mW / 2;
    int32_t y = (int32_t)sy - 28;
    fnSc(0, 0, 0, 220);
    fnDt(txt, (int64_t)len, x + 1, y + 1, 500, 1000, 0, 0);
    fnSc(r, g, b, 255);
    fnDt(txt, (int64_t)len, x, y, 500, 1000, 0, 0);
}
void __fastcall hkUd(uintptr_t rnd) {
    oUd(rnd);
    gUiOk.store(true);
    if (!nAct.load()) return;
    if (gLkM.load() == 0) {
        static int uLkTk = 0;
        if (gCapReq.exchange(false) || (++uLkTk % 15 == 0)) {
            void capMyLk();
            capMyLk();
        }
    }
    if (!rnd) return;
    uintptr_t lp = *(uintptr_t*)(gB + o::Lpp);
    if (lp != 0) {
        uintptr_t mAs = *(uintptr_t*)(lp + o::mAs);
        v3 p = (mAs != 0) ? *(v3*)(mAs + 0x1A0) : *(v3*)(lp + o::cPos);
        p.y += 105.0f;
        char me[32]{};
        gMn(me, sizeof(me));
        dTg(rnd, p, me, 120, 230, 255);
    }
    uintptr_t rm = rM.load();
    if (rm != 0 && rm == gLkM.load()) {
        uintptr_t mAs = *(uintptr_t*)(rm + o::mAs);
        v3 p = (mAs != 0) ? *(v3*)(mAs + 0x1A0) : *(v3*)(rm + o::cPos);
        p.y += 105.0f;
        char fr[32]{};
        {
            std::lock_guard<std::mutex> lk(chMtx);
            memcpy(fr, gFn, sizeof(fr));
        }
        if (!fr[0]) snprintf(fr, sizeof(fr), gHost.load() ? "Player 2" : "Player 1");
        dTg(rnd, p, fr, 255, 210, 100);
    }
}
template <typename T>
inline T rd(uintptr_t adr) {
    return *(T*)adr;
}
template <typename T>
inline void wr(uintptr_t adr, const T& v) {
    *(T*)adr = v;
}
std::atomic<int> exCnt{ 0 };
LONG CALLBACK vehFn(PEXCEPTION_POINTERS ep) {
    DWORD c = ep->ExceptionRecord->ExceptionCode;
    if (c == EXCEPTION_ACCESS_VIOLATION || c == EXCEPTION_INT_DIVIDE_BY_ZERO ||
        c == EXCEPTION_FLT_DIVIDE_BY_ZERO || c == EXCEPTION_FLT_INVALID_OPERATION) {
        uintptr_t ad = (uintptr_t)ep->ExceptionRecord->ExceptionAddress;
        if (gB != 0 && ad >= gB && ad < gB + 0x300000) {
            if (exCnt.fetch_add(1) < 5) {
                printf("EXN code=0x%08X rva=0x%llX rw=%llu fault=0x%llX\n",
                    c, (unsigned long long)(ad - gB),
                    (unsigned long long)ep->ExceptionRecord->ExceptionInformation[0],
                    (unsigned long long)ep->ExceptionRecord->ExceptionInformation[1]);
            }
        }
    }
    return EXCEPTION_CONTINUE_SEARCH;
}
typedef uintptr_t(__fastcall* tEd)(uintptr_t sec, uintptr_t sg, uintptr_t pos, int32_t flg);
tEd oEd = nullptr;
void appendRec(uint32_t id, uint32_t flg, std::vector<uint8_t>& out) {
    LkItHdr ih{};
    ih.id = id;
    ih.flg = flg;
    const uint8_t* recPtr = nullptr;
    if ((id & 0xC0000000u) != 0 && fnFindIdx && fnGetRec) {
        uintptr_t tbl = (id & 0x80000000u) ? rd<uintptr_t>(gB + o::tblPtr) : rd<uintptr_t>(gB + o::tbl2Ptr);
        if (tbl) {
            int32_t idx = fnFindIdx(tbl, id & 0x3FFFFFFFu);
            if (idx >= 0) {
                RecDesc desc{};
                if (fnGetRec(tbl, idx, &desc) && desc.data && desc.sz1 > 0 && desc.sz1 <= 16384) {
                    ih.recLen = desc.sz1;
                    recPtr = (const uint8_t*)desc.data;
                }
            }
        }
    }
    size_t pos = out.size();
    out.resize(pos + sizeof(LkItHdr) + ih.recLen);
    memcpy(out.data() + pos, &ih, sizeof(LkItHdr));
    if (ih.recLen > 0 && recPtr) {
        memcpy(out.data() + pos + sizeof(LkItHdr), recPtr, ih.recLen);
    }
}
uint32_t importRec(uint32_t id, const uint8_t* recBytes, uint32_t recLen, uint32_t& savedRaw, bool forceTbl0) {
    uint32_t useId = id;
    if ((id & 0xC0000000u) != 0 && recLen > 0 && fnAllocId && fnFindIdx && fnFindOrIns && fnSetRec) {
        int tSlot = forceTbl0 ? 0 : ((id & 0x80000000u) ? 0 : 1);
        uintptr_t tbl = (tSlot == 0) ? rd<uintptr_t>(gB + o::tblPtr) : rd<uintptr_t>(gB + o::tbl2Ptr);
        if (tbl) {
            if (savedRaw == 0 || fnFindIdx(tbl, savedRaw) < 0) {
                savedRaw = fnAllocId(tbl);
            }
            int32_t idx = -1;
            fnFindOrIns(tbl, savedRaw, &idx);
            if (idx >= 0) {
                RecDesc desc{ recBytes, recLen, recLen, 0x38 };
                fnSetRec(tbl, idx, &desc);
                useId = ((tSlot == 0) ? 0x80000000u : 0x40000000u) | savedRaw;
            }
        }
    }
    return useId;
}
void buildLkBuf(uintptr_t ch, std::vector<uint8_t>& out);
int apLkBuf(uintptr_t sg, const uint8_t* buf, size_t len);
void capMyLk();
uintptr_t __fastcall hkEd(uintptr_t sec, uintptr_t sg, uintptr_t pos, int32_t flg) {
    uintptr_t caller = (uintptr_t)_ReturnAddress() - gB;
    uintptr_t cur = rd<uintptr_t>(gB + o::ccPtr);
    if (nAct.load() && sg != 0 && sg == cur) {
        capMyLk();
    }
    if (caller == 0x12D89D && sg != 0 && sg != cur && fnAddIt) {
        if (nAct.load()) {
            if (gHasFrLk.load()) {
                std::vector<uint8_t> fr;
                {
                    std::lock_guard<std::mutex> lk(chMtx);
                    fr = gFrLkBuf;
                }
                int nIt = apLkBuf(sg, fr.data(), fr.size());
                printf("cloned FRIEND look & %d items (%zu bytes) onto Practice opponent!\n", nIt, fr.size());
            }
            else {
                printf("waiting for friend look...\n");
            }
        }
        else if (cur != 0) {
            std::vector<uint8_t> me;
            buildLkBuf(cur, me);
            int nIt = apLkBuf(sg, me.data(), me.size());
            printf("cloned local look & %d items onto Practice opponent!\n", nIt);
        }
    }
    bool didGr = false;
    uint32_t bkW0I = 0, bkW0F = 0, bkW1I = 0, bkW1F = 0, bkGnd = 0;
    std::vector<BkIt> bkIts;
    if (sg != 0 && sg == cur && fnAddIt) {
        ldGr();
        GrCfg gc;
        { std::lock_guard<std::mutex> lk(grMtx); gc = gGr; }
        if (gc.on) {
            bkW0I = rd<uint32_t>(sg + o::sgW0Id); bkW0F = rd<uint32_t>(sg + o::sgW0Fl);
            bkW1I = rd<uint32_t>(sg + o::sgW1Id); bkW1F = rd<uint32_t>(sg + o::sgW1Fl);
            int32_t ic = rd<int32_t>(sg + o::sgItC);
            uintptr_t ia = rd<uintptr_t>(sg + o::sgItA);
            if (ia && ic > 0 && ic <= 64) {
                for (int i = 0; i < ic; ++i)
                    bkIts.push_back({ rd<uint32_t>(ia + i * 8), rd<uint32_t>(ia + i * 8 + 4) });
            }
            if (gc.w0 >= 0) { wr<uint32_t>(sg + o::sgW0Id, (uint32_t)gc.w0); wr<uint32_t>(sg + o::sgW0Fl, 0); }
            if (gc.w1 >= 0) { wr<uint32_t>(sg + o::sgW1Id, (uint32_t)gc.w1); wr<uint32_t>(sg + o::sgW1Fl, 0); }
            if (!gc.its.empty()) {
                wr<int32_t>(sg + o::sgItC, 0);
                for (uint32_t id : gc.its) fnAddIt(sg, id, 0);
            }
            bkGnd = rd<uint32_t>(sg + o::sgGnd);
            if (gc.race >= 1) {
                wr<uint32_t>(sg + o::sgGnd, (bkGnd & ~0xFF00u) | (((uint32_t)(gc.race - 1) & 0xFFu) << 8));
            }
            didGr = true;
        }
    }
    uintptr_t act = oEd(sec, sg, pos, flg);
    if (didGr) {
        wr<uint32_t>(sg + o::sgW0Id, bkW0I); wr<uint32_t>(sg + o::sgW0Fl, bkW0F);
        wr<uint32_t>(sg + o::sgW1Id, bkW1I); wr<uint32_t>(sg + o::sgW1Fl, bkW1F);
        wr<int32_t>(sg + o::sgItC, 0);
        wr<uint32_t>(sg + o::sgGnd, bkGnd);
        for (const auto& kv : bkIts) fnAddIt(sg, kv.id, kv.fl);
    }
    if (caller == 0x12D89D && act != 0) {
        uintptr_t mot = rd<uintptr_t>(act + 0x160);
        if (mot) {
            gLk.store(gLt.load());
            gLkM.store(mot);
            rM.store(0);
            rAi.store(0);
            gLt.store(0);
            gLk.store(0);
            printf("Practice opponent locked: 0x%llX\n", (unsigned long long)mot);
        }
        {
            std::lock_guard<std::mutex> lk(sMtx);
            gRh1 = 0.5f; gRh2 = 1.0f; gRh3 = 1.0f; gRsk = 1.0f;
            gRko = 0; gHasR = false; hRs = false;
            gD2.store(0.0f); gD3.store(0.0f); gOk.store(0);
            gA2 = 0.0f; gA3 = 0.0f; gP2 = 0.0f; gP3 = 0.0f;
            gHp = false; gPOk = 0;
            riSt.dH2 = 0.0f; riSt.dH3 = 0.0f; riSt.oKf = 0;
        }
    }
    return act;
}
void buildLkBuf(uintptr_t ch, std::vector<uint8_t>& out) {
    LkHdr h{};
    h.bld = rd<uint64_t>(ch + o::sgBld);
    h.hgt = rd<float>(ch + o::sgHgt);
    h.prp = rd<float>(ch + o::sgPrp);
    h.skn = rd<uint32_t>(ch + o::sgSkn);
    h.dtl = rd<uint32_t>(ch + o::sgDtl);
    h.hcl = rd<uint32_t>(ch + o::sgHcl);
    h.hst = rd<uint32_t>(ch + o::sgHst);
    h.fce = rd<uint32_t>(ch + o::sgFce);
    h.sz = rd<float>(ch + o::sgSz);
    h.gnd = rd<uint32_t>(ch + o::sgGnd);
    h.ex1 = rd<uint32_t>(ch + o::sgEx1);
    h.cmp = rd<uint32_t>(ch + o::sgCmp);
    h.age = rd<float>(ch + o::sgAge);
    h.sl1 = rd<float>(ch + o::sgSl1);
    h.sl2 = rd<float>(ch + o::sgSl2);
    h.sl3 = rd<float>(ch + o::sgSl3);
    h.sl4 = rd<float>(ch + o::sgSl4);
    h.sd = rd<uint32_t>(ch + o::sgSd);
    h.ex2 = rd<uint32_t>(ch + o::sgEx2);
    memcpy(h.mrp, (const void*)(ch + o::sgMrp), 40);
    GrCfg gc;
    { std::lock_guard<std::mutex> lk(grMtx); gc = gGr; }
    bool useGr = (gc.on && ch == rd<uintptr_t>(gB + o::ccPtr));
    int32_t cnt = rd<int32_t>(ch + o::sgItC);
    uintptr_t arr = rd<uintptr_t>(ch + o::sgItA);
    if (cnt < 0) cnt = 0;
    if (cnt > 64) cnt = 64;
    h.itCnt = (useGr && !gc.its.empty()) ? (int32_t)gc.its.size() : ((arr != 0) ? cnt : 0);
    gMn(h.nm, sizeof(h.nm));
    out.assign(sizeof(LkHdr), 0);
    if (useGr && gc.race >= 1) {
        h.gnd = (h.gnd & ~0xFF00u) | (((uint32_t)(gc.race - 1) & 0xFFu) << 8);
    }
    memcpy(out.data(), &h, sizeof(LkHdr));
    uint32_t w0i = rd<uint32_t>(ch + o::sgW0Id), w0f = rd<uint32_t>(ch + o::sgW0Fl);
    uint32_t w1i = rd<uint32_t>(ch + o::sgW1Id), w1f = rd<uint32_t>(ch + o::sgW1Fl);
    if (useGr) {
        if (gc.w0 >= 0) { w0i = (uint32_t)gc.w0; w0f = 0; }
        if (gc.w1 >= 0) { w1i = (uint32_t)gc.w1; w1f = 0; }
    }
    appendRec(w0i, w0f, out);
    appendRec(w1i, w1f, out);
    if (useGr && !gc.its.empty()) {
        for (uint32_t id : gc.its) {
            appendRec(id, 0, out);
        }
    }
    else {
        for (int i = 0; i < h.itCnt; ++i) {
            appendRec(rd<uint32_t>(arr + i * 8), rd<uint32_t>(arr + i * 8 + 4), out);
        }
    }
}
int apLkBuf(uintptr_t sg, const uint8_t* buf, size_t len) {
    if (len < sizeof(LkHdr)) return 0;
    LkHdr h{};
    memcpy(&h, buf, sizeof(LkHdr));
    wr<uint64_t>(sg + o::sgBld, h.bld);
    wr<float>(sg + o::sgHgt, h.hgt);
    wr<float>(sg + o::sgPrp, h.prp);
    wr<uint32_t>(sg + o::sgSkn, h.skn);
    wr<uint32_t>(sg + o::sgDtl, h.dtl);
    wr<uint32_t>(sg + o::sgHcl, h.hcl);
    wr<uint32_t>(sg + o::sgHst, h.hst);
    wr<uint32_t>(sg + o::sgFce, h.fce);
    wr<float>(sg + o::sgSz, h.sz);
    wr<uint32_t>(sg + o::sgGnd, h.gnd);
    wr<uint32_t>(sg + o::sgEx1, h.ex1);
    wr<float>(sg + o::sgAge, h.age);
    wr<float>(sg + o::sgSl1, h.sl1);
    wr<float>(sg + o::sgSl2, h.sl2);
    wr<float>(sg + o::sgSl3, h.sl3);
    wr<float>(sg + o::sgSl4, h.sl4);
    wr<uint32_t>(sg + o::sgSd, h.sd);
    wr<uint32_t>(sg + o::sgEx2, h.ex2);
    memcpy((void*)(sg + o::sgMrp), h.mrp, 40);
    {
        std::lock_guard<std::mutex> lk(chMtx);
        memcpy(gFn, h.nm, 31);
        gFn[31] = '\0';
    }
    wr<int32_t>(sg + o::sgItC, 0);
    size_t off = sizeof(LkHdr);
    for (int w = 0; w < 2; ++w) {
        if (off + sizeof(LkItHdr) > len) return 0;
        LkItHdr wh{};
        memcpy(&wh, buf + off, sizeof(LkItHdr));
        off += sizeof(LkItHdr);
        if (off + wh.recLen > len) return 0;
        uint32_t uWi = importRec(wh.id, buf + off, wh.recLen, gRemWepIds[w], false);
        off += wh.recLen;
        if (w == 0) {
            wr<uint32_t>(sg + o::sgW0Id, uWi);
            wr<uint32_t>(sg + o::sgW0Fl, wh.flg);
        }
        else {
            wr<uint32_t>(sg + o::sgW1Id, uWi);
            wr<uint32_t>(sg + o::sgW1Fl, wh.flg);
        }
    }
    int applied = 0;
    for (int i = 0; i < h.itCnt && i < 64; ++i) {
        if (off + sizeof(LkItHdr) > len) break;
        LkItHdr ih{};
        memcpy(&ih, buf + off, sizeof(LkItHdr));
        off += sizeof(LkItHdr);
        if (off + ih.recLen > len) break;
        uint32_t useId = ih.id;
        if ((ih.id & 0xC0000000u) != 0 && ih.recLen > 0 && fnAllocId && fnFindIdx && fnFindOrIns && fnSetRec) {
            int tSlot = (ih.id & 0x80000000u) ? 0 : 1;
            uintptr_t tbl = (tSlot == 0) ? rd<uintptr_t>(gB + o::tblPtr) : rd<uintptr_t>(gB + o::tbl2Ptr);
            if (tbl) {
                uint32_t rawId = gRemIds[tSlot][i];
                if (rawId == 0 || fnFindIdx(tbl, rawId) < 0) {
                    rawId = fnAllocId(tbl);
                    gRemIds[tSlot][i] = rawId;
                }
                int32_t idx = -1;
                fnFindOrIns(tbl, rawId, &idx);
                if (idx >= 0) {
                    RecDesc desc{ buf + off, ih.recLen, ih.recLen, 0x38 };
                    fnSetRec(tbl, idx, &desc);
                    useId = ((tSlot == 0) ? 0x80000000u : 0x40000000u) | rawId;
                }
            }
        }
        off += ih.recLen;
        if (fnAddIt) {
            fnAddIt(sg, useId, ih.flg);
            ++applied;
        }
    }
    return applied;
}
void capMyLk() {
    uintptr_t ch = rd<uintptr_t>(gB + o::ccPtr);
    if (!ch || rd<uintptr_t>(ch) != (gB + o::vSgCh)) return;
    std::vector<uint8_t> tmp;
    buildLkBuf(ch, tmp);
    if (tmp.size() < sizeof(LkHdr) || tmp.size() > 32768) return;
    std::lock_guard<std::mutex> lk(chMtx);
    if (!gHasMyLk.load() || tmp != gMyLkBuf) {
        gMyLkBuf = std::move(tmp);
        ++gMyLkVer;
        gHasMyLk.store(true);
        gPeerAck.store(false);
        printf("my look packed (ver=%u, %zu bytes, w0=0x%X, w1=0x%X)\n",
            gMyLkVer, gMyLkBuf.size(),
            rd<uint32_t>(ch + o::sgW0Id), rd<uint32_t>(ch + o::sgW1Id));
    }
}
void __fastcall hkAct(uintptr_t m, int32_t id, int32_t pw, uint8_t fr) {
    uintptr_t lp = rd<uintptr_t>(gB + o::Lpp);
    if (m != 0 && m == lp) {
        gPw.store(pw);
        gFr.store(fr);
        gAid.store(id);
    }
    oAct(m, id, pw, fr);
}
Nps cap(uintptr_t m) {
    Nps s{};
    s.pos = rd<v3>(m + o::cPos);
    s.ang = rd<float>(m + o::cAng);
    s.mDv = rd<v3>(m + o::mDv);
    s.mMg = rd<float>(m + o::mMg);
    s.aDv = rd<v3>(m + o::aDv);
    s.lDr = rd<v3>(m + o::lDr);
    s.tDr = rd<v3>(m + o::tDr);
    s.spd = rd<float>(m + o::spd);
    s.cmS = rd<int32_t>(m + o::cmS);
    bool mId = (gAid.load() == s.cmS);
    s.aPw = mId ? gPw.load() : 0;
    s.aFr = mId ? gFr.load() : 0;
    s.swP = rd<float>(m + o::swP);
    s.dH2 = gD2.load();
    s.dH3 = gD3.load();
    s.oKf = gOk.load();
    s.aPw = gPw.load();
    s.aFr = gFr.load();
    s.acF = rd<uint32_t>(m + o::acF);
    s.wSt = rd<uint32_t>(m + o::wSt);
    s.iFl = rd<uint32_t>(m + o::iFl);
    s.cB1 = rd<uint8_t>(m + o::cB1);
    s.cB2 = rd<uint8_t>(m + o::cB2);
    s.cB3 = rd<uint8_t>(m + o::cB3);
    s.cB3_ = rd<uint8_t>(m + o::cB3_);
    s.cB4 = rd<uint8_t>(m + o::cB4);
    s.cB5 = rd<uint8_t>(m + o::cB5);
    s.cMd = rd<uint8_t>(m + o::cMd);
    s.hp1 = rd<float>(m + o::hp1);
    s.hp2 = rd<float>(m + o::hp2);
    s.hp3 = rd<float>(m + o::hp3);
    s.skS = rd<float>(m + o::skS);
    s.isKo = (rd<uint32_t>(m + o::st1) == 0xA00u) ? 1 : 0;
    uintptr_t bh = rd<uintptr_t>(m + o::mBh);
    if (bh != 0) {
        s.aSt = rd<int32_t>(bh + o::aSt);
        s.gSt = rd<int32_t>(bh + o::gSt);
        s.aAc = rd<int32_t>(bh + o::aAc);
        s.mMd = rd<int32_t>(bh + o::mMd);
        s.aFl = rd<uint32_t>(bh + o::aFl);
        s.swT = rd<int32_t>(bh + o::swT);
        s.mBs = rd<int32_t>(bh + o::mBs);
        s.bR1 = rd<uint8_t>(bh + o::bR1);
        s.bR2 = rd<uint8_t>(bh + o::bR2);
    }
    return s;
}
void apl(uintptr_t m, const Nps& s, bool wPos) {
    if (wPos && fnShp && (s.pos.x != 0.0f || s.pos.z != 0.0f)) {
        v3 cur = rd<v3>(m + o::cPos);
        v3 d = { s.pos.x - cur.x, s.pos.y - cur.y, s.pos.z - cur.z };
        float d2 = d.x * d.x + d.y * d.y + d.z * d.z;
        if (d2 > 40000.0f && d2 < 25000000.0f) {
            printf("SHP cur=(%.1f,%.1f,%.1f) -> s=(%.1f,%.1f,%.1f) d=(%.1f,%.1f,%.1f)\n",
                cur.x, cur.y, cur.z, s.pos.x, s.pos.y, s.pos.z, d.x, d.y, d.z);
            fnShp(m, &d);
        }
    }
    wr<v3>(m + o::mDvP, s.mDv);
    wr<v3>(m + o::mDv, s.mDv);
    wr<float>(m + o::mMg, s.mMg);
    wr<v3>(m + o::aDvP, s.aDv);
    wr<v3>(m + o::aDv, s.aDv);
    wr<v3>(m + o::lDr, s.lDr);
    wr<v3>(m + o::tDr, s.tDr);
    wr<float>(m + o::spd, s.spd);
    wr<uint32_t>(m + o::iFl, s.iFl);
    wr<uint32_t>(m + o::acF, (rd<uint32_t>(m + o::acF) & ~0x04u) | (s.acF & 0x04u));
    wr<uint32_t>(m + o::wSt, (rd<uint32_t>(m + o::wSt) & ~0x30u) | (s.wSt & 0x30u));
    int32_t wc = rd<int32_t>(m + o::wCnt);
    if (wc > 0 && wc <= 2) {
        if (rd<uintptr_t>(m + o::wCur) == 0) {
            wr<uintptr_t>(m + o::wCur, rd<uintptr_t>(m + o::wArr));
        }
        for (int i = 0; i < wc; ++i) {
            if (rd<uintptr_t>(m + o::wBdy + i * 8) == 0) {
                uintptr_t wp = rd<uintptr_t>(m + o::wArr + i * 8);
                if (wp && fnWbp) {
                    uintptr_t bd = fnWbp(wp);
                    if (bd) wr<uintptr_t>(m + o::wBdy + i * 8, bd);
                }
            }
        }
    }
    uint32_t cS1 = rd<uint32_t>(m + o::st1);
    if (!(cS1 & 0x300u)) {
        wr<uint8_t>(m + o::cB1, s.cB1);
        wr<uint8_t>(m + o::cB2, s.cB2);
    }
    wr<uint8_t>(m + o::cB3, s.cB3);
    wr<uint8_t>(m + o::cB3_, s.cB3_);
    wr<uint8_t>(m + o::cB4, s.cB4);
    wr<uint8_t>(m + o::cB5, s.cB5);
    wr<uint8_t>(m + o::cMd, s.cMd);
    uintptr_t bh = rd<uintptr_t>(m + o::mBh);
    if (bh != 0) {
        wr<int32_t>(bh + o::aSt, s.aSt);
        wr<int32_t>(bh + o::gSt, s.gSt);
        wr<int32_t>(bh + o::aAc, s.aAc);
        wr<int32_t>(bh + o::mMd, s.mMd);
        wr<uint32_t>(bh + o::aFl, s.aFl);
        wr<int32_t>(bh + o::swT, s.swT);
        wr<int32_t>(bh + o::mBs, s.mBs);
        wr<uint8_t>(bh + o::bR1, s.bR1);
        wr<uint8_t>(bh + o::bR2, s.bR2);
    }
    wr<int32_t>(m + o::cbQ, 0);
    int32_t curC = rd<int32_t>(m + o::cmS);
    bool iSb = ((cS1 & 0xAC0u) != 0 || cS1 == 2 || (curC >= 13 && curC != 19));
    if (oAct && !iSb && curC != s.cmS) {
        bool isSwing = (s.cmS >= 5 && s.cmS <= 12);
        bool isStance = (s.cmS == 0 || s.cmS == 3 || s.cmS == 4 || s.cmS == 19);
        if ((isSwing && s.cMd != 0 && rd<uintptr_t>(m + o::wCur) != 0) ||
            (isStance && (curC < 5 || curC > 12 || s.cMd == 0))) {
            uintptr_t tbl = rd<uintptr_t>(m + o::aTbl);
            if (tbl != 0 && rd<uintptr_t>(tbl + (uintptr_t)s.cmS * 8) != 0) {
                if (isStance) wr<int32_t>(m + o::idlSt, s.cmS);
                if (isStance || rd<uintptr_t>(m + o::wCur) != 0) {
                    oAct(m, s.cmS, s.aPw, s.aFr);
                }
            }
        }
    }
    wr<float>(m + o::swP, s.swP);
}
void __fastcall hkKo(uintptr_t m) {
    uintptr_t lp = rd<uintptr_t>(gB + o::Lpp);
    if (nAct.load() && gLkM.load() != 0 && m != 0 && m == lp) {
        return;
    }
    oKo(m);
}
void apVt(uintptr_t m, float h1, float h2, float h3, float sk, uint8_t ko) {
    wr<float>(m + o::hp1, h1);
    wr<float>(m + o::hp2, h2);
    wr<float>(m + o::hp3, h3);
    wr<float>(m + o::skS, sk);
    if (ko && oKo && rd<uintptr_t>(m + o::mAs) != 0 && rd<uint32_t>(m + o::st1) != 0xA00u) {
        oKo(m);
    }
}
void __fastcall hkMt(uintptr_t m) {
    uintptr_t lp = rd<uintptr_t>(gB + o::Lpp);
    if (lp == 0) {
        gLkM.store(0);
        rM.store(0);
        rAi.store(0);
        std::lock_guard<std::mutex> lk(sMtx);
        hLs = false;
        gHasR = false;
        hRs = false;
        gRh1 = 0.5f; gRh2 = 1.0f; gRh3 = 1.0f; gRsk = 1.0f; gRko = 0;
        oMt(m);
        gD2.store(0.0f); gD3.store(0.0f); gOk.store(0);
        gA2 = 0.0f; gA3 = 0.0f; gP2 = 0.0f; gP3 = 0.0f;
        gHp = false; gPOk = 0;
        riSt.dH2 = 0.0f; riSt.dH3 = 0.0f; riSt.oKf = 0;
        return;
    }
    if (m == lp) {
        uint64_t tk = gLt.fetch_add(1) + 1;
        if (gLkM.load() != 0 && (tk - gLk.load()) > 20) {
            gLkM.store(0);
            rM.store(0);
            rAi.store(0);
        }
        static int lkTick = 0;
        if (gCapReq.exchange(false) || (nAct.load() && (!gHasMyLk.load() || (gLkM.load() == 0 && (++lkTick % 30 == 0))))) {
            capMyLk();
        }
        Nps s = cap(m);
        bool hasN = (nAct.load() && gLkM.load() != 0);
        float p2 = rd<float>(m + o::hp2);
        float p3 = rd<float>(m + o::hp3);
        bool doKo = false;
        {
            std::lock_guard<std::mutex> lk(sMtx);
            loSt = s;
            hLs = true;
            if (hasN && hRs) {
                if (riSt.dH2 < gA2 || riSt.dH3 < gA3) {
                    gA2 = riSt.dH2;
                    gA3 = riSt.dH3;
                }
                float s2 = riSt.dH2 - gA2;
                float s3 = riSt.dH3 - gA3;
                if (s2 > 0.0f) {
                    p2 -= s2; if (p2 < 0.0f) p2 = 0.0f;
                    wr<float>(m + o::hp2, p2);
                    gA2 = riSt.dH2;
                }
                if (s3 > 0.0f) {
                    p3 -= s3; if (p3 < 0.0f) p3 = 0.0f;
                    wr<float>(m + o::hp3, p3);
                    gA3 = riSt.dH3;
                }
                if (riSt.oKf && !gPOk) doKo = true;
                gPOk = riSt.oKf;
            }
        }
        oMt(m);
        if (hasN) {
            if (rd<float>(m + o::hp2) < p2) wr<float>(m + o::hp2, p2);
            if (rd<float>(m + o::hp3) < p3) wr<float>(m + o::hp3, p3);
            if (doKo && oKo && rd<uintptr_t>(m + o::mAs) != 0 && rd<uint32_t>(m + o::st1) != 0xA00u) {
                oKo(m);
            }
        }
        return;
    }
    if (m != 0) {
        uintptr_t lk = gLkM.load();
        if (lk == 0 || m != lk) { oMt(m); return; }
        gLk.store(gLt.load());
        uintptr_t curAi = rd<uintptr_t>(m + o::mBh);
        if (rM.load() != m || (rAi.load() == 0 && curAi != 0)) {
            rM.store(m);
            rAi.store(curAi);
            printf("remote m: 0x%llX | ai: 0x%llX\n", (unsigned long long)m, (unsigned long long)curAi);
        }
        Nps snap{};
        bool doMr = false, doNt = false;
        if (fMr.load()) {
            std::lock_guard<std::mutex> lk(sMtx);
            if (hLs) { snap = loSt; doMr = true; }
        }
        else if (nAct.load()) {
            std::lock_guard<std::mutex> lk(sMtx);
            if (hRs) { snap = riSt; doNt = true; }
        }
        if (doMr) {
            snap.pos.x += 200.0f;
            snap.mDv.x += 200.0f;
            snap.aDv.x += 200.0f;
            apl(m, snap, fPs.load());
        }
        else if (doNt) {
            apl(m, snap, fPs.load());
        }
        oMt(m);
        if (doMr || doNt) wr<int32_t>(m + o::cbQ, 0);
        if (doNt) {
            float c2 = rd<float>(m + o::hp2);
            float c3 = rd<float>(m + o::hp3);
            if (!gHp) {
                gP2 = c2; gP3 = c3; gHp = true;
            }
            else {
                if (c2 < gP2) {
                    float d = gP2 - c2;
                    if (d < 0.99f) gD2.store(gD2.load() + d);
                }
                if (c3 < gP3) {
                    float d = gP3 - c3;
                    if (d < 0.99f) gD3.store(gD3.load() + d);
                }
                gP2 = c2; gP3 = c3;
            }
            gOk.store((rd<uint32_t>(m + o::st1) == 0xA00u) ? 1 : 0);
        }
        return;
    }
    oMt(m);
}
void __fastcall hkMau(uintptr_t a) {
    if ((fRa.load() || fMr.load() || nAct.load()) && a == rAi.load() && a != 0) {
        if ((fMr.load() || nAct.load()) && fnBex) {
            uintptr_t m = rd<uintptr_t>(a + 0x28);
            if (m == rM.load() && m != 0 && !(rd<uint32_t>(m + o::st1) & 0x800u)) {
                fnBex(a);
            }
        }
        return;
    }
    oMau(a);
}
int rdIp(char* outIp, size_t capSz, uint16_t& prt) {
    prt = 27777;
    FILE* fp = nullptr;
    if (fopen_s(&fp, "ip.txt", "rb") != 0 || !fp) {
        if (fopen_s(&fp, "ip.txt", "wb") == 0 && fp) {
            fprintf(fp,
                "; Write 'host' on the host PC.\r\n"
                "; On the client PC, write the host IPv4 (e.g. 192.168.1.5 or VPN IP).\r\n"
                "host\r\n");
            fclose(fp);
        }
        snprintf(outIp, capSz, "0.0.0.0");
        return 1;
    }
    char ln[128]{};
    char val[128]{};
    while (fgets(ln, sizeof(ln), fp)) {
        for (int i = 0; ln[i]; ++i) {
            if (ln[i] == ';' || ln[i] == '#') { ln[i] = '\0'; break; }
        }
        char* s = trm(ln);
        if (s[0]) {
            snprintf(val, sizeof(val), "%s", s);
            break;
        }
    }
    fclose(fp);
    if (!val[0]) return 0;

    char* col = strchr(val, ':');
    if (col) {
        *col = '\0';
        int p = atoi(col + 1);
        if (p > 0 && p <= 65535) prt = (uint16_t)p;
    }
    char* s = trm(val);
    char low[64]{};
    size_t n = strlen(s);
    if (n >= sizeof(low)) n = sizeof(low) - 1;
    for (size_t i = 0; i < n; ++i) low[i] = (char)tolower((unsigned char)s[i]);
    low[n] = '\0';

    if (strcmp(low, "host") == 0 || strcmp(low, "0.0.0.0") == 0) {
        snprintf(outIp, capSz, "0.0.0.0");
        return 1;
    }
    snprintf(outIp, capSz, "%s", s);
    return 2;
}
void nTh(bool iH, const char* tIp, uint16_t prt) {
    WSADATA w{};
    if (WSAStartup(MAKEWORD(2, 2), &w) != 0) return;
    SOCKET sk = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (sk == INVALID_SOCKET) { WSACleanup(); return; }
    u_long nb = 1;
    ioctlsocket(sk, FIONBIO, &nb);
    sockaddr_in pA{};
    bool hP = false;

    if (iH) {
        sockaddr_in bA{};
        bA.sin_family = AF_INET;
        bA.sin_addr.s_addr = INADDR_ANY;
        bA.sin_port = htons(prt);
        if (bind(sk, (sockaddr*)&bA, sizeof(bA)) == SOCKET_ERROR) {
            printf("bind err %d\n", WSAGetLastError());
            nAct.store(false);
            closesocket(sk); WSACleanup(); return;
        }
        printf("host on %d\n", prt);
    }
    else {
        pA.sin_family = AF_INET;
        pA.sin_port = htons(prt);
        inet_pton(AF_INET, tIp, &pA.sin_addr);
        hP = true;
        printf("join %s:%d\n", tIp, prt);
    }
    int reuse = 1;
        setsockopt(sk, SOL_SOCKET, SO_REUSEADDR, (const char*)&reuse, sizeof(reuse));
        pA.sin_family = AF_INET;
        pA.sin_port = htons(prt);
        if (inet_pton(AF_INET, tIp, &pA.sin_addr) != 1) {
            printf("bad ip in ip.txt: %s\n", tIp);
            nAct.store(false);
            closesocket(sk); WSACleanup(); return;
        }
        hP = true;
        printf("join %s:%d\n", tIp, prt);
    gHost.store(iH);
    gHost.store(iH);
    gHasFrLk.store(false);
    gPeerAck.store(false);
    gRxVer = 0;
    gRxTot = 0;
    nAct.store(true);
    uint32_t sq = 0;
    int chTick = 0;

    while (iRun.load() && nAct.load()) {
        uint8_t buf[1024]{};
        sockaddr_in fr{};
        while (true) {
            int fl = sizeof(fr);
            int n = recvfrom(sk, (char*)buf, sizeof(buf), 0, (sockaddr*)&fr, &fl);
            if (n <= 4) break;
            uint32_t mgc = *(uint32_t*)buf;

            if (iH && (mgc == 0x45584C4E || mgc == 0x45584348 || mgc == 0x45584341) &&
                (!hP || fr.sin_addr.s_addr != pA.sin_addr.s_addr || fr.sin_port != pA.sin_port)) {
                pA = fr;
                hP = true;
                printf("peer connected\n");
            }
            if (iH && (mgc == 0x45584C4E || mgc == 0x45584348 || mgc == 0x45584341) &&
                (!hP || fr.sin_addr.s_addr != pA.sin_addr.s_addr || fr.sin_port != pA.sin_port)) {
                pA = fr;
                hP = true;
                gPeerAck.store(false);
                gHasFrLk.store(false);
                {
                    std::lock_guard<std::mutex> lk(chMtx);
                    gRxVer = 0; gRxTot = 0;
                    gRxTmp.clear(); gRxMsk.clear();
                }
                printf("peer connected\n");
            }
            if (mgc == 0x45584C4E && n == sizeof(Nps)) {
                std::lock_guard<std::mutex> lk(sMtx);
                memcpy(&riSt, buf, sizeof(Nps));
                hRs = true;
            }
            else if (mgc == 0x45584348 && n == sizeof(Ncc)) {
                Ncc* cc = (Ncc*)buf;
                if (cc->tot >= sizeof(LkHdr) && cc->tot <= 32768 && cc->off + cc->len <= cc->tot && cc->len <= 900 && (cc->off % 900) == 0) {
                    std::lock_guard<std::mutex> lk(chMtx);
                    if (gRxVer != cc->ver || gRxTot != cc->tot) {
                        gRxVer = cc->ver;
                        gRxTot = cc->tot;
                        gRxTmp.assign(cc->tot, 0);
                        gRxMsk.assign((cc->tot + 899) / 900, 0);
                    }
                    memcpy(gRxTmp.data() + cc->off, cc->d, cc->len);
                    gRxMsk[cc->off / 900] = 1;
                    bool all = true;
                    for (uint8_t b : gRxMsk) if (!b) { all = false; break; }
                    if (all) {
                        bool chg = (!gHasFrLk.load() || gFrLkBuf != gRxTmp);
                        gFrLkBuf = gRxTmp;
                        gHasFrLk.store(true);
                        if (gFrLkBuf.size() >= sizeof(LkHdr)) {
                            const LkHdr* fh = (const LkHdr*)gFrLkBuf.data();
                            memcpy(gFn, fh->nm, 31);
                            gFn[31] = '\0';
                        }
                        if (chg) printf("friend look ready! (ver=%u, %zu bytes)\n", cc->ver, gFrLkBuf.size());
                        Nca ack{ 0x45584341, cc->ver };
                        sendto(sk, (const char*)&ack, sizeof(ack), 0, (sockaddr*)&fr, sizeof(fr));
                    }
                }
            }
            else if (mgc == 0x45584341 && n == sizeof(Nca)) {
                Nca* ack = (Nca*)buf;
                std::lock_guard<std::mutex> lk(chMtx);
                if (ack->ver != 0 && ack->ver == gMyLkVer) {
                    gPeerAck.store(true);
                }
            }
        }
        if (hP) {
            Nps out{};
            bool okS = false;
            {
                std::lock_guard<std::mutex> lk(sMtx);
                if (hLs) {
                    out = loSt;
                    out.rHp1 = gRh1;
                    out.rHp2 = gRh2;
                    out.rHp3 = gRh3;
                    out.rSkS = gRsk;
                    out.rIsKo = gRko;
                    out.hasR = gHasR ? 1 : 0;
                    okS = true;
                }
            }
            if (okS) {
                out.mgc = 0x45584C4E;
                out.isH = iH ? 1 : 0;
                out.sq = ++sq;
                sendto(sk, (const char*)&out, sizeof(out), 0, (sockaddr*)&pA, sizeof(pA));
            }
            if (gHasMyLk.load() && !gPeerAck.load() && (chTick++ % 4 == 0)) {
                std::vector<uint8_t> mc;
                uint32_t ver = 0;
                {
                    std::lock_guard<std::mutex> lk(chMtx);
                    mc = gMyLkBuf;
                    ver = gMyLkVer;
                }
                for (size_t off = 0; off < mc.size(); off += 900) {
                    Ncc cc{};
                    cc.ver = ver;
                    cc.tot = (uint16_t)mc.size();
                    cc.off = (uint16_t)off;
                    cc.len = (uint16_t)((mc.size() - off > 900) ? 900 : (mc.size() - off));
                    memcpy(cc.d, mc.data() + off, cc.len);
                    sendto(sk, (const char*)&cc, sizeof(cc), 0, (sockaddr*)&pA, sizeof(pA));
                }
            }
            else if (!gHasMyLk.load() && !iH && (chTick++ % 20 == 0)) {
                Nca ping{ 0x45584341, 0 };
                sendto(sk, (const char*)&ping, sizeof(ping), 0, (sockaddr*)&pA, sizeof(pA));
            }
        }
        Sleep(16);
    }
    nAct.store(false);
    closesocket(sk);
    WSACleanup();
}
DWORD WINAPI mTh(LPVOID lp) {
    AllocConsole();
    FILE* f = nullptr;
    freopen_s(&f, "CONOUT$", "w", stdout);
    printf("exanima 0950 lan v23\n");
    printf("F1 freeze | F2 host | F3 join | F4 vitals | F6 posSync | F8 repack char | F9 items races\n");
    gB = (uintptr_t)GetModuleHandleA(nullptr);
    AddVectoredExceptionHandler(1, vehFn);
    fnAddIt = (tAddIt)(gB + o::addItFn);
    fnAllocId = (tAllocId)(gB + o::allocIdFn);
    fnFindIdx = (tFindIdx)(gB + o::findIdxFn);
    fnFindOrIns = (tFindOrIns)(gB + o::findOrInsFn);
    fnSetRec = (tSetRec)(gB + o::setRecFn);
    fnGetRec = (tGetRec)(gB + o::getRecFn);
    fnShp = (tShp)(gB + o::shpFn);
    fnBex = (tBex)(gB + o::bexFn);
    fnKo = (tKo)(gB + o::koFn);
    fnAct = (tAct)(gB + o::actFn);
    fnWbp = (tWbp)(gB + o::wbpFn);
    fnIstm = (tIstm)(gB + o::istmFn);
    fnSwr = (tSwr)(gB + o::swrFn);
    fnNsg = (tNsg)(gB + o::nsgFn);
    fnSrw = (tSrw)(gB + o::srwFn);
    fnSrr = (tSrr)(gB + o::srrFn);
    fnSpc = (tSpc)(gB + o::spcFn);
    fnWc = (tWc)(gB + o::wCf);
    fnCs = (tCs)(gB + o::cSf);
    fnUm = (tUm)(gB + o::uMf);
    fnBf = (tBf)(gB + o::bFf);
    fnSt = (tSt)(gB + o::sTf);
    fnSc = (tSc)(gB + o::sCf);
    fnTw = (tTw)(gB + o::tWf);
    fnDt = (tDt)(gB + o::dTf);
    MH_CreateHook((void*)(gB + o::mtFn), &hkMt, (void**)&oMt);
    MH_CreateHook((void*)(gB + o::mauFn), &hkMau, (void**)&oMau);
    MH_CreateHook((void*)(gB + o::actFn), &hkAct, (void**)&oAct);
    MH_CreateHook((void*)(gB + o::koFn), &hkKo, (void**)&oKo);
    //MH_CreateHook((void*)(gB + o::umtFn), &hkUmt, (void**)&oUmt);
    //MH_CreateHook((void*)(gB + o::sp1Fn), &hkSp1, (void**)&oSp1);
    //MH_CreateHook((void*)(gB + o::sp2Fn), &hkSp2, (void**)&oSp2);
    MH_CreateHook((void*)(gB + o::edFn), &hkEd, (void**)&oEd);
    MH_CreateHook((void*)(gB + o::uDf), &hkUd, (void**)&oUd);
    MH_EnableHook(MH_ALL_HOOKS);
    printf("hooks ok\n");
    ldGr();
    uint16_t tmpPrt = 27777;
    rdIp(gTgtIp, sizeof(gTgtIp), tmpPrt);
    while (iRun.load()) {
        static bool aSt = false;
        if (!aSt && gUiOk.load()) {
            aSt = true;
            uint16_t prt = 27777;
            int md = rdIp(gTgtIp, sizeof(gTgtIp), prt);
            if (md == 1) {
                gHost.store(true);
                gCapReq.store(true);
                nAct.store(true);
                gNt = std::thread(nTh, true, "0.0.0.0", prt);
            }
            else if (md == 2) {
                gHost.store(false);
                gCapReq.store(true);
                nAct.store(true);
                gNt = std::thread(nTh, false, gTgtIp, prt);
            }
            else {
                printf("ip.txt empty - net idle\n");
            }
        }
        HWND fg = GetForegroundWindow();
        DWORD fPid = 0;
        if (fg) GetWindowThreadProcessId(fg, &fPid);
        if (fPid != GetCurrentProcessId() && fg != GetConsoleWindow()) {
            Sleep(50);
            continue;
        }
        if (GetAsyncKeyState(VK_F1) & 1) {
            bool nx = !fRa.load(); fRa.store(nx);
            printf("freeze = %d\n", nx ? 1 : 0);
        }
        if (GetAsyncKeyState(VK_F7) & 1) {
            nAct.store(false);
            if (gNt.joinable()) gNt.join();
            printf("net stopped\n");
        }
        if (GetAsyncKeyState(VK_F4) & 1) {
            uintptr_t lp = rd<uintptr_t>(gB + o::Lpp);
            uintptr_t rm = rM.load();
            if (lp) printf("ME  hp2:%.3f hp3:%.3f ko:%d\n", rd<float>(lp + o::hp2), rd<float>(lp + o::hp3), rd<uint32_t>(lp + o::st1) == 0xA00u ? 1 : 0);
            if (rm) printf("REM hp2:%.3f hp3:%.3f ko:%d\n", rd<float>(rm + o::hp2), rd<float>(rm + o::hp3), rd<uint32_t>(rm + o::st1) == 0xA00u ? 1 : 0);
            if (lp) printf("ME_W wCnt=%d wCur=0x%llX cmS=%d cMd=%d e98=%d acF=0x%X wSt=0x%X\n",
                rd<int32_t>(lp + o::wCnt), (unsigned long long)rd<uintptr_t>(lp + o::wCur),
                rd<int32_t>(lp + o::cmS), rd<uint8_t>(lp + o::cMd), rd<int32_t>(lp + 0xE98),
                rd<uint32_t>(lp + o::acF), rd<uint32_t>(lp + o::wSt));
            if (rm) printf("RM_W wCnt=%d wCur=0x%llX cmS=%d cMd=%d e98=%d acF=0x%X wSt=0x%X\n",
                rd<int32_t>(rm + o::wCnt), (unsigned long long)rd<uintptr_t>(rm + o::wCur),
                rd<int32_t>(rm + o::cmS), rd<uint8_t>(rm + o::cMd), rd<int32_t>(rm + 0xE98),
                rd<uint32_t>(rm + o::acF), rd<uint32_t>(rm + o::wSt));
            uintptr_t ch = rd<uintptr_t>(gB + o::ccPtr);
            if (ch) {
                int32_t cnt = rd<int32_t>(ch + 0x84);
                uintptr_t arr = rd<uintptr_t>(ch + 0x88);
                printf("CHAR face=0x%X sz=%.2f gen=0x%X race=0x%X items=%d\n",
                    rd<uint32_t>(ch + 0x4C), rd<float>(ch + 0x50),
                    rd<uint32_t>(ch + 0x54), rd<uint32_t>(ch + 0x64), cnt);
                if (arr && cnt > 0 && cnt < 40) {
                    for (int i = 0; i < cnt; ++i) {
                        printf("  item[%d]: id=0x%X flg=0x%X\n", i, rd<uint32_t>(arr + i * 8), rd<uint32_t>(arr + i * 8 + 4));
                    }
                    printf("  c64=[%X,%X,%X,%X] f0=%d 138=%d 148=%d 168=%d\n",
                        rd<uint32_t>(ch + 0x64), rd<uint32_t>(ch + 0x68),
                        rd<uint32_t>(ch + 0x6C), rd<uint32_t>(ch + 0x70),
                        rd<int32_t>(ch + 0xF0), rd<int32_t>(ch + 0x138),
                        rd<int32_t>(ch + 0x148), rd<int32_t>(ch + 0x168));
                    int32_t c138 = rd<int32_t>(ch + 0x138);
                    uintptr_t a138 = rd<uintptr_t>(ch + 0x140);
                    if (a138 && c138 > 0 && c138 < 40) {
                        for (int i = 0; i < c138; ++i)
                            printf("  138[%d]: id=0x%X flg=0x%X\n", i, rd<uint32_t>(a138 + i * 8), rd<uint32_t>(a138 + i * 8 + 4));
                    }
                }
            }
        }
        if (GetAsyncKeyState(VK_F5) & 1) {
            bool nx = !fMr.load(); fMr.store(nx);
            printf("mirror = %d\n", nx ? 1 : 0);
        }
        if (GetAsyncKeyState(VK_F6) & 1) {
            bool nx = !fPs.load(); fPs.store(nx);
            printf("posSync = %d\n", nx ? 1 : 0);
        }
        if (GetAsyncKeyState(VK_F8) & 1) {
            ldGr();
            gCapReq.store(true);
            printf("gear.ini reloaded\n");
        }
        Sleep(50);
    }
    nAct.store(false);
    if (gNt.joinable()) gNt.join();
    MH_DisableHook(MH_ALL_HOOKS);
    MH_Uninitialize();
    return 0;
}
BOOL APIENTRY DllMain(HMODULE hm, DWORD rs, LPVOID) {
    if (rs == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hm);
        if (MH_Initialize() == MH_OK) {
            if (GetModuleHandleW(L"user32.dll")) {
                MH_CreateHookApi(L"user32.dll", "FindWindowA", &hkFwA, (void**)&oFwA);
                MH_EnableHook(MH_ALL_HOOKS);
            }
        }
        CreateThread(nullptr, 0, mTh, hm, 0, nullptr);
    }
    else if (rs == DLL_PROCESS_DETACH) {
        iRun.store(false);
        nAct.store(false);
    }
    return TRUE;
}