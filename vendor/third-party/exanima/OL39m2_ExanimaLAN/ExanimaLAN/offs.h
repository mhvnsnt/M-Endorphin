#pragma once
#include <cstdint>

struct v3 {
    float x, y, z;
};

namespace o {
    constexpr uintptr_t Lpp = 0x4DD660;
    constexpr uintptr_t cep = 0x4DBA90;
    constexpr uintptr_t ccPtr = 0x4DD6C0; // current TSGCharacter*
    constexpr uintptr_t stmPtr = 0x4DCB00; // global TDataStream*
    constexpr uintptr_t vSgCh = 0x301728; // TSGCharacter VMT
    constexpr uintptr_t tblPtr = 0x4DC800;  // 0x80000000 items table
    constexpr uintptr_t tbl2Ptr = 0x4DC810; // 0x40000000 items table
    constexpr uintptr_t mtFn = 0x163060;
    constexpr uintptr_t mauFn = 0x0B2280;
    constexpr uintptr_t shpFn = 0x173EC0;
    constexpr uintptr_t bexFn = 0x0AB330;
    constexpr uintptr_t koFn = 0x1512B0;
    constexpr uintptr_t actFn = 0x173910;
    constexpr uintptr_t wbpFn = 0x151780;
    constexpr uintptr_t umtFn = 0x173B10; // UpdateMotileTransform
    // serialize / spawn
    constexpr uintptr_t istmFn = 0x10F4F0;
    constexpr uintptr_t swrFn = 0x0208E0;
    constexpr uintptr_t nsgFn = 0x10EE70;
    constexpr uintptr_t srwFn = 0x110AD0;
    constexpr uintptr_t srrFn = 0x111E80;
    constexpr uintptr_t spcFn = 0x17F760;
    constexpr uintptr_t sp1Fn = 0x17EEC0;
    constexpr uintptr_t sp2Fn = 0x17F0B0;
    // motile
    constexpr uintptr_t mAs = 0x0018;
    constexpr uintptr_t hp1 = 0x0588;
    constexpr uintptr_t hp2 = 0x058C;
    constexpr uintptr_t wCnt = 0x0910;
    constexpr uintptr_t wArr = 0x0918;
    constexpr uintptr_t wBdy = 0x0968;
    constexpr uintptr_t wCur = 0x0978;
    constexpr uintptr_t aTbl = 0x09A0;
    constexpr uintptr_t cmS = 0x09A8;
    constexpr uintptr_t lDr = 0x0A34;
    constexpr uintptr_t mDv = 0x0AA0;
    constexpr uintptr_t mDvP = 0x0AC8;
    constexpr uintptr_t pPos = 0x0B28;
    constexpr uintptr_t cPos = 0x0B34;
    constexpr uintptr_t mMg = 0x0CA4;
    constexpr uintptr_t aDv = 0x0CA8;
    constexpr uintptr_t aDvP = 0x0CB4;
    constexpr uintptr_t tDr = 0x0CE4;
    constexpr uintptr_t mBh = 0x0D28;
    constexpr uintptr_t st1 = 0x0DDC;
    constexpr uintptr_t st2 = 0x0DE0;
    constexpr uintptr_t spd = 0x0FBC;
    constexpr uintptr_t acF = 0x1000;
    constexpr uintptr_t wSt = 0x1050;
    constexpr uintptr_t idlSt = 0x0E98;
    constexpr uintptr_t hp3 = 0x10A0;
    constexpr uintptr_t iFl = 0x10DC;
    constexpr uintptr_t skS = 0x128C;
    constexpr uintptr_t pAng = 0x12B4;
    constexpr uintptr_t cAng = 0x12B8;
    constexpr uintptr_t cB1 = 0x12CA;
    constexpr uintptr_t cB2 = 0x12CB;
    constexpr uintptr_t cB3_ = 0x12D3;
    constexpr uintptr_t cB4 = 0x12D4;
    constexpr uintptr_t cB5 = 0x12D5;
    constexpr uintptr_t cB3 = 0x12D6;
    constexpr uintptr_t cMd = 0x12DE;
    constexpr uintptr_t edFn = 0x0ED020; // main character spawner
    constexpr uintptr_t addItFn = 0x112EB0; // add item to TSGCharacter
    constexpr uintptr_t allocIdFn = 0x1013B0;
    constexpr uintptr_t findIdxFn = 0x101490;
    constexpr uintptr_t findOrInsFn = 0x101520;
    constexpr uintptr_t setRecFn = 0x101710;
    constexpr uintptr_t getRecFn = 0x101940;
    constexpr uintptr_t swP = 0x0A18;
    constexpr uintptr_t cbQ = 0x0DA8;
    // behaviour
    constexpr uintptr_t aSt = 0x0030;
    constexpr uintptr_t gSt = 0x004C;
    constexpr uintptr_t aAc = 0x0050;
    constexpr uintptr_t mMd = 0x0090;
    constexpr uintptr_t aFl = 0x009C;
    constexpr uintptr_t swT = 0x01F8;
    constexpr uintptr_t mBs = 0x08B8;
    constexpr uintptr_t bR1 = 0x0959;
    constexpr uintptr_t bR2 = 0x095B;
    // sgCharacter (TSGCharacter)
    constexpr uintptr_t sgBld = 0x002C;
    constexpr uintptr_t sgHgt = 0x0034;
    constexpr uintptr_t sgPrp = 0x0038;
    constexpr uintptr_t sgSkn = 0x003C;
    constexpr uintptr_t sgDtl = 0x0040;
    constexpr uintptr_t sgHcl = 0x0044;
    constexpr uintptr_t sgHst = 0x0048;
    constexpr uintptr_t sgFce = 0x004C;
    constexpr uintptr_t sgSz = 0x0050;
    constexpr uintptr_t sgGnd = 0x0054;
    constexpr uintptr_t sgEx1 = 0x005C;
    constexpr uintptr_t sgCmp = 0x0064;
    constexpr uintptr_t sgW0Id = 0x0064;
    constexpr uintptr_t sgW0Fl = 0x0068;
    constexpr uintptr_t sgW1Id = 0x006C;
    constexpr uintptr_t sgW1Fl = 0x0070;
    constexpr uintptr_t sgItC = 0x0084;
    constexpr uintptr_t sgItA = 0x0088;
    constexpr uintptr_t sgAge = 0x0090;
    constexpr uintptr_t sgSl1 = 0x00A8;
    constexpr uintptr_t sgSl2 = 0x00AC;
    constexpr uintptr_t sgSl3 = 0x00B0;
    constexpr uintptr_t sgSl4 = 0x00B4;
    constexpr uintptr_t sgSd = 0x00B8;
    constexpr uintptr_t sgEx2 = 0x00BC;
    constexpr uintptr_t sgMrp = 0x00C0; // 40 bytes (0xC0..0xE7)
    // UI & WorldToScreen (name tags)
    constexpr uintptr_t rDp = 0x4DCB70;
    constexpr uintptr_t fNp = 0x4877A0;
    constexpr uintptr_t cFp = 0x487530;
    constexpr uintptr_t uSp = 0x59EF60;
    constexpr uintptr_t uDf = 0x1B6A20;
    constexpr uintptr_t wCf = 0x018980;
    constexpr uintptr_t cSf = 0x04BD50;
    constexpr uintptr_t uMf = 0x20B470;
    constexpr uintptr_t bFf = 0x026B40;
    constexpr uintptr_t sTf = 0x1F1360;
    constexpr uintptr_t sCf = 0x1F1390;
    constexpr uintptr_t tWf = 0x028210;
    constexpr uintptr_t dTf = 0x027A60;
}