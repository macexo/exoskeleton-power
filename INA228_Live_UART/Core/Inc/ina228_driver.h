/*
 * ina228_driver.h
 *
 *  Created on: Dec 12, 2025
 *      Author: cnvih
 */

#ifndef INA228_DRIVER_H
#define INA228_DRIVER_H

#include "stm32f4xx_hal.h"
#include <stdint.h>

/* ================= USER CONFIG ================= */
//#define INA228_I2C_ADDRESS   (0x4A << 1)   // 7-bit address shifted for HAL
#define INA228_I2C_ADDRESS 	 (0x40 << 1)
/* =============================================== */

/* INA228 register map (subset) */
#define INA228_REG_CONFIG        0x00
#define INA228_REG_BUS_VOLTAGE   0x05
#define INA228_REG_CURRENT       0x07
#define INA228_REG_POWER         0x08
#define INA228_REG_DEVICE_ID     0x3F

/* Public API */
HAL_StatusTypeDef INA228_Init(uint8_t addr, float shunt_res_ohms);

HAL_StatusTypeDef INA228_ReadVoltage(uint8_t addr, float *voltage_V);
HAL_StatusTypeDef INA228_ReadCurrent(uint8_t addr, float *current_A);
HAL_StatusTypeDef INA228_ReadPower  (uint8_t addr, float *power_W);

HAL_StatusTypeDef INA228_CheckHealth(uint8_t addr, uint8_t *healthy);

#endif /* INA228_DRIVER_H */
