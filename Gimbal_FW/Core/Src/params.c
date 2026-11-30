/* Kontrol parametrelerinin dahili Flash'a kaydı */
#include "params.h"
#include "control.h"
#include <string.h>
#include <stddef.h>

#define SIHIRLI   0x424D4947u   /* "GIMB" */
#define SURUM     4u /* 4: 'oto' alanı eklendi */           /* CtrlParams yapısı ya da güvenlik varsayılanları değişince artır.
                                   3: açı sınırı 30° -> 40° (eski kayıttaki 30° yok sayılsın) */

typedef struct {
  uint32_t   sihirli;
  uint32_t   surum;
  uint32_t   boyut;
  CtrlParams prm;
  uint32_t   crc;
} Kayit;

/* CRC-32 (IEEE 802.3), tablo kullanmadan: birkaç yüz bayt için yeterince hızlı ve az yer kaplar */
static uint32_t crc32(const uint8_t *p, uint32_t n)
{
  uint32_t c = 0xFFFFFFFFu;
  while (n--) {
    c ^= *p++;
    for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
  }
  return ~c;
}

void Params_Defaults(void)
{
  memcpy((void *)&prm, &prm_varsayilan, sizeof(CtrlParams));
}

PrmSonuc Params_Load(void)
{
  const Kayit *k = (const Kayit *)PARAMS_ADRES;
  if (k->sihirli != SIHIRLI) return PRM_YOK;
  if (k->surum != SURUM || k->boyut != sizeof(CtrlParams)) return PRM_SURUM;
  if (crc32((const uint8_t *)k, offsetof(Kayit, crc)) != k->crc) return PRM_CRC;
  memcpy((void *)&prm, &k->prm, sizeof(CtrlParams));
  return PRM_OK;
}

static PrmSonuc sayfa_sil(void)
{
  FLASH_EraseInitTypeDef e = {0};
  uint32_t hatali = 0;
  e.TypeErase   = FLASH_TYPEERASE_PAGES;
  e.PageAddress = PARAMS_ADRES;
  e.NbPages     = 1;
  return (HAL_FLASHEx_Erase(&e, &hatali) == HAL_OK) ? PRM_OK : PRM_YAZMA_HATA;
}

PrmSonuc Params_Save(void)
{
  /* Flash silme/yazma sırasında işlemci Flash'tan kod okuyamaz ve ~20 ms durur:
     kontrol döngüsü de durur. Bu yüzden motor çalışırken kayıt yapılmaz. */
  if (st.state == ST_CALIS || st.state == ST_ESIK || st.state == ST_MANUEL) return PRM_MESGUL;

  Kayit k;
  memset(&k, 0, sizeof k);
  k.sihirli = SIHIRLI;
  k.surum   = SURUM;
  k.boyut   = sizeof(CtrlParams);
  memcpy(&k.prm, (const void *)&prm, sizeof(CtrlParams));
  k.crc     = crc32((const uint8_t *)&k, offsetof(Kayit, crc));

  HAL_FLASH_Unlock();
  PrmSonuc s = sayfa_sil();
  const uint32_t *w = (const uint32_t *)&k;
  for (uint32_t i = 0; s == PRM_OK && i < (sizeof k + 3) / 4; i++) {
    if (HAL_FLASH_Program(FLASH_TYPEPROGRAM_WORD, PARAMS_ADRES + 4 * i, w[i]) != HAL_OK) s = PRM_YAZMA_HATA;
  }
  HAL_FLASH_Lock();

  /* Geri okuyup doğrula */
  if (s == PRM_OK && memcmp((const void *)PARAMS_ADRES, &k, sizeof k) != 0) s = PRM_YAZMA_HATA;
  return s;
}

PrmSonuc Params_Erase(void)
{
  if (st.state == ST_CALIS || st.state == ST_ESIK || st.state == ST_MANUEL) return PRM_MESGUL;
  HAL_FLASH_Unlock();
  PrmSonuc s = sayfa_sil();
  HAL_FLASH_Lock();
  return s;
}

const char *Params_Sonuc(PrmSonuc s)
{
  switch (s) {
    case PRM_OK:         return "OK";
    case PRM_YOK:        return "kayit yok";
    case PRM_SURUM:      return "eski surum kaydi (yok sayildi)";
    case PRM_CRC:        return "CRC hatali (bozuk kayit)";
    case PRM_YAZMA_HATA: return "Flash yazma hatasi";
    case PRM_MESGUL:     return "RED: once 's' ile motoru durdur";
    default:             return "?";
  }
}
