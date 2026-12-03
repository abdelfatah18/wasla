import type { IntlShape } from "react-intl";
import { z } from "zod";

export const PASSWORD_MIN = 10;

export const emailRule = (intl: IntlShape) =>
  z
    .string()
    .trim()
    .min(1, intl.formatMessage({ id: "error.required" }))
    .email(intl.formatMessage({ id: "error.email" }));

export const passwordRule = (intl: IntlShape) =>
  z
    .string()
    .min(1, intl.formatMessage({ id: "error.required" }))
    .min(PASSWORD_MIN, intl.formatMessage({ id: "error.passwordMin" }, { min: PASSWORD_MIN }));

export const requiredText = (intl: IntlShape) =>
  z.string().trim().min(1, intl.formatMessage({ id: "error.required" }));
