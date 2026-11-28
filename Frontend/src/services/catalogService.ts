import { httpClient } from "../api/httpClient";
import { InscriptionStatus, Modality, Role } from "../types";

export const catalogService = {
  async getRoles(): Promise<Role[]> {
    const { data } = await httpClient.get<Role[]>("/roles/");
    return data;
  },

  async getModalities(): Promise<Modality[]> {
    const { data } = await httpClient.get<Modality[]>("/modalities/");
    return data;
  },

  async getInscriptionStatuses(): Promise<InscriptionStatus[]> {
    const { data } = await httpClient.get<InscriptionStatus[]>("/inscription-statuses/");
    return data;
  },
};
