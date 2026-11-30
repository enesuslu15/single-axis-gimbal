/* Kontrol parametrelerinin dahili Flash'a kaydı
 *
 * Yer: 64 KB Flash'ın son 1 KB sayfası, 0x0800FC00.
 * Bağlayıcı betiğinde (STM32F103C8TX_FLASH.ld) FLASH uzunluğu 63K yapıldı: program bu sayfaya taşamaz.
 * Biçim: [sihirli sayı | sürüm | boyut | CtrlParams | CRC32]
 * Sihirli sayı, sürüm, boyut ya da CRC tutmazsa kayıt yok sayılır, varsayılanlar kullanılır.
 */
#ifndef PARAMS_H
#define PARAMS_H

#include "main.h"

#define PARAMS_ADRES   0x0800FC00u

typedef enum {
  PRM_OK = 0,
  PRM_YOK,          /* sayfa boş ya da sihirli sayı yok */
  PRM_SURUM,        /* farklı sürümün kaydı (yapı değişmiş) */
  PRM_CRC,          /* bozuk kayıt */
  PRM_YAZMA_HATA,
  PRM_MESGUL        /* motor çalışırken yazılmaz */
} PrmSonuc;

PrmSonuc Params_Load(void);    /* geçerliyse prm'ye kopyalar */
PrmSonuc Params_Save(void);    /* yalnız motor dururken */
PrmSonuc Params_Erase(void);   /* kaydı sil (bir sonraki açılışta varsayılanlar) */
void     Params_Defaults(void);/* RAM'deki prm'yi derleme anındaki varsayılanlara döndür */
const char *Params_Sonuc(PrmSonuc s);

#endif
