export const presets = {
  novice: {
    label: 'Novice',
    epsilon_target: 0.15,
    K: 3.0,
    tau_delay: 350,
    sigma_motor: 0.12,
  },
  intermediate: {
    label: 'Intermediate',
    epsilon_target: 0.06,
    K: 10.0,
    tau_delay: 200,
    sigma_motor: 0.05,
  },
  expert: {
    label: 'Expert',
    epsilon_target: 0.03,
    K: 25.0,
    tau_delay: 100,
    sigma_motor: 0.02,
  },
};
