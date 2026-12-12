#include <stdint.h>

#define REG32(address) (*(volatile uint32_t *)(address))

#define RCC_CR         REG32(0x40021000u)
#define RCC_CFGR       REG32(0x40021004u)
#define RCC_APB2ENR    REG32(0x40021018u)
#define FLASH_ACR      REG32(0x40022000u)
#define GPIOC_CRH      REG32(0x40011004u)
#define GPIOC_BSRR     REG32(0x40011010u)
#define GPIOC_BRR      REG32(0x40011014u)
#define SYST_CSR       REG32(0xE000E010u)
#define SYST_RVR       REG32(0xE000E014u)
#define SYST_CVR       REG32(0xE000E018u)

#define LED_PIN        (1u << 13)
#define HSI_HZ         8000000u
#define SYSCLK_HZ      72000000u

static int wait_mask_set(volatile uint32_t *reg, uint32_t mask)
{
    for (uint32_t timeout = 1000000u; timeout > 0u; --timeout) {
        if ((*reg & mask) == mask) {
            return 1;
        }
    }
    return 0;
}

static int wait_sws(uint32_t value)
{
    for (uint32_t timeout = 1000000u; timeout > 0u; --timeout) {
        if ((RCC_CFGR & (3u << 2)) == value) {
            return 1;
        }
    }
    return 0;
}

static uint32_t clock_init(void)
{
    RCC_CR |= (1u << 16); /* HSE on */
    if (!wait_mask_set(&RCC_CR, 1u << 17)) {
        return HSI_HZ; /* Stay on reset-default HSI if the board has no 8 MHz HSE. */
    }

    FLASH_ACR = (FLASH_ACR & ~7u) | (1u << 4) | 2u; /* Prefetch + 2 wait states */

    RCC_CFGR &= ~((0xFu << 4) | (7u << 8) | (7u << 11) |
                  (1u << 16) | (1u << 17) | (0xFu << 18));
    RCC_CFGR |= (4u << 8) | (1u << 16) | (7u << 18); /* APB1 /2, HSE x9 */

    RCC_CR |= (1u << 24); /* PLL on */
    if (!wait_mask_set(&RCC_CR, 1u << 25)) {
        RCC_CFGR &= ~3u; /* Select HSI as a safe fallback. */
        (void)wait_sws(0u);
        return HSI_HZ;
    }

    RCC_CFGR = (RCC_CFGR & ~3u) | 2u; /* SYSCLK = PLL */
    if (!wait_sws(2u << 2)) {
        RCC_CFGR &= ~3u;
        (void)wait_sws(0u);
        return HSI_HZ;
    }
    return SYSCLK_HZ;
}

static void systick_init(uint32_t clock_hz)
{
    SYST_CSR = 0u;
    SYST_RVR = (clock_hz / 1000u) - 1u;
    SYST_CVR = 0u;
    SYST_CSR = (1u << 2) | 1u; /* processor clock, polling mode, enabled */
}

static void delay_ms(uint32_t milliseconds)
{
    while (milliseconds-- > 0u) {
        while ((SYST_CSR & (1u << 16)) == 0u) {
            /* COUNTFLAG is set when the 1 ms SysTick period elapses. */
        }
    }
}

int main(void)
{
    const uint32_t clock_hz = clock_init();
    systick_init(clock_hz);

    RCC_APB2ENR |= (1u << 4); /* GPIOC clock */
    (void)RCC_APB2ENR;
    GPIOC_CRH = (GPIOC_CRH & ~(0xFu << 20)) | (0x2u << 20); /* PC13, 2 MHz push-pull */

    GPIOC_BRR = LED_PIN; /* Blue Pill PC13 LED is active low: start on. */
    for (;;) {
        delay_ms(500u);
        GPIOC_BSRR = LED_PIN;
        delay_ms(500u);
        GPIOC_BRR = LED_PIN;
    }
}
