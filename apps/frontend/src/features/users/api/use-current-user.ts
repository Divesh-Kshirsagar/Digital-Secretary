import { useQuery } from "@tanstack/react-query";
import { api } from "../../../api";

export const userKeys = {
  all: ["users"] as const,
  current: () => [...userKeys.all, "me"] as const,
};

export const useCurrentUser = () => {
  return useQuery({
    queryKey: userKeys.current(),
    queryFn: async () => {
      const { data, error } = await api.GET("/api/v1/users/me");
      
      if (error) {
        throw new Error(JSON.stringify(error));
      }
      
      // StandardResponse wraps the actual payload in a 'data' envelope
      return data?.data;
    },
  });
};
