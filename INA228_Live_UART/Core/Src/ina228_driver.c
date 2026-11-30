/*
 * ina228_driver.c
 *
 *  Created on: Dec 12, 2025
 *      Author: cnvih
 */


#include "ina228_driver.h"
#include "i2c.h"      // provides hi2c1
#include <string.h>

/* ================= Scaling constants =================
   These are conservative defaults.
   You can refine them later if needed.
*/
#define INA228_BUS_VOLTAGE_LSB   1.25e-6f   // 1.25 µV per bit
#define INA228_CURRENT_LSB       1.0e-6f    // 1 µA per bit (placeholder)
#define INA228_POWER_LSB         25.0e-6f   // 25 µW per bit
/* ==================================================== */

static HAL_StatusTypeDef INA228_ReadReg24(uint8_t addr, uint8_t reg, uint32_t *value)
{
    uint8_t buf[3];

    HAL_StatusTypeDef ret = HAL_I2C_Mem_Read(
        &hi2c1,
        addr,
        reg,
        I2C_MEMADD_SIZE_8BIT,
        buf,
        3,
        HAL_MAX_DELAY
    );

    if (ret != HAL_OK)
        return ret;

    *value = ((uint32_t)buf[0] << 16) |
             ((uint32_t)buf[1] << 8)  |
             ((uint32_t)buf[2]);

    return HAL_OK;
}

static HAL_StatusTypeDef INA228_WriteReg16(uint8_t addr, uint8_t reg, uint16_t value)
{
    uint8_t buf[2];
    buf[0] = (uint8_t)(value >> 8);
    buf[1] = (uint8_t)(value & 0xFF);

    return HAL_I2C_Mem_Write(
        &hi2c1,
        addr,
        reg,
        I2C_MEMADD_SIZE_8BIT,
        buf,
        2,
        HAL_MAX_DELAY
    );
}

/* ---------------------------------------------------- */
/* Initialize INA228                                    */
/* ---------------------------------------------------- */
HAL_StatusTypeDef INA228_Init(uint8_t addr, float shunt_res_ohms)
{
    (void)shunt_res_ohms;  // reserved for future calibration use

    /* Basic configuration:
       - Continuous conversion
       - Default averaging
       - No alerts
    */
    uint16_t config = 0x4127;

    return INA228_WriteReg16(addr, INA228_REG_CONFIG, config);
}

/* ---------------------------------------------------- */
/* Read bus voltage (Volts)                             */
/* ---------------------------------------------------- */
HAL_StatusTypeDef INA228_ReadVoltage(uint8_t addr, float *voltage_V)
{
    uint32_t raw;
    HAL_StatusTypeDef ret = INA228_ReadReg24(addr, INA228_REG_BUS_VOLTAGE, &raw);
    if (ret != HAL_OK)
        return ret;

    *voltage_V = (float)raw * INA228_BUS_VOLTAGE_LSB;
    return HAL_OK;
}

/* ---------------------------------------------------- */
/* Read current (Amps)                                  */
/* ---------------------------------------------------- */
HAL_StatusTypeDef INA228_ReadCurrent(uint8_t addr, float *current_A)
{
    uint32_t raw;
    HAL_StatusTypeDef ret = INA228_ReadReg24(addr, INA228_REG_CURRENT, &raw);
    if (ret != HAL_OK)
        return ret;

    /* Signed 24-bit */
    if (raw & 0x800000)
        raw |= 0xFF000000;

    *current_A = (float)((int32_t)raw) * INA228_CURRENT_LSB;
    return HAL_OK;
}

/* ---------------------------------------------------- */
/* Read power (Watts)                                   */
/* ---------------------------------------------------- */
HAL_StatusTypeDef INA228_ReadPower(uint8_t addr, float *power_W)
{
    uint32_t raw;
    HAL_StatusTypeDef ret = INA228_ReadReg24(addr, INA228_REG_POWER, &raw);
    if (ret != HAL_OK)
        return ret;

    *power_W = (float)raw * INA228_POWER_LSB;
    return HAL_OK;
}

/* ---------------------------------------------------- */
/* Health check: I2C presence only (robust)             */
/* ---------------------------------------------------- */
HAL_StatusTypeDef INA228_CheckHealth(uint8_t addr, uint8_t *healthy)
{
    uint8_t dummy;

    if (HAL_I2C_Mem_Read(
            &hi2c1,
            addr,
            INA228_REG_DEVICE_ID,
            I2C_MEMADD_SIZE_8BIT,
            &dummy,
            1,
            100
        ) == HAL_OK)
    {
        *healthy = 1;
    }
    else
    {
        *healthy = 0;
    }

    return HAL_OK;
}
