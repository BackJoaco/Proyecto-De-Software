<template>
  <span class="tag-item" :style="pillStyle">
    <i class='bx  bxs-price-tag'    ></i>
    <span>{{ text }}</span>
  </span>
</template>

<script>
export default {
  name: "TagPill",
  props: {
    text: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      colorPalette: [
        // --- Azules y Celestes ---
        { bg: "#DBEAFE", text: "#1E40AF" }, // Blue (Azul estándar)
        { bg: "#E0F2FE", text: "#075985" }, // Sky (Celeste cielo)
        { bg: "#CFFAFE", text: "#155F75" }, // Cyan (Turquesa claro)
        { bg: "#E0E7FF", text: "#3730A3" }, // Indigo (Azul índigo profundo)

        // --- Verdes y Mentas ---
        { bg: "#D1FAE5", text: "#065F46" }, // Green (Verde estándar)
        { bg: "#CCFBF1", text: "#115E59" }, // Teal (Verde azulado)
        { bg: "#ECFCCB", text: "#3F6212" }, // Lime (Verde lima vibrante)

        // --- Calidos (Rojos, Naranjas, Amarillos) ---
        { bg: "#FEE2E2", text: "#991B1B" }, // Red (Rojo estándar)
        { bg: "#FFE4E6", text: "#9F1239" }, // Rose (Rosa rojizo elegante)
        { bg: "#FFEDD5", text: "#9A3412" }, // Orange (Naranja)
        { bg: "#FEF3C7", text: "#92400E" }, // Amber (Ámbar/Miel)
        { bg: "#FEF9C3", text: "#854D0E" }, // Yellow (Amarillo sol, texto oscuro para leerse bien)

        // --- Violetas y Rosas ---
        { bg: "#EDE9FE", text: "#5B21B6" }, // Violet (Violeta azulado)
        { bg: "#F3E8FF", text: "#6B21A8" }, // Purple (Púrpura real)
        { bg: "#FAE8FF", text: "#86198F" }, // Fuchsia (Fucsia vibrante)
        { bg: "#FCE7F3", text: "#9D174D" }, // Pink (Rosa estándar)

        // --- Especiales ---
        { bg: "#FFD6D6", text: "#820000" }, // Salmon (Un rojo más suave pastel)
      ],
    };
  },
  computed: {
    selectedColors() {
      let hash = 0;
      for (let i = 0; i < this.text.length; i++) {
        hash = this.text.charCodeAt(i) + ((hash << 5) - hash);
        hash = hash & hash; // Convertir a 32bit integer
      }

      const index = Math.abs(hash) % this.colorPalette.length;
      return this.colorPalette[index];
    },
    pillStyle() {
      return {
        backgroundColor: this.selectedColors.bg,
        color: this.selectedColors.text,
      };
    },
  },
};
</script>

<style scoped>
.tag-item {
  padding: 0.3rem 0.8rem;
  border-radius: 8px;
  font-size: 0.9rem;

  font-weight: 500;
  line-height: 1.25;
  cursor: inherit;
  transition: all 0.2s ease;
}
.tag-item i {
  font-size: 1.1em;
}
</style>
