import peliculaImg from "../assets/images/pelicula_residencial_bh_1797993232852.jpg";
import refrigeracaoImg from "../assets/images/refrigeracao_split_bh_1797993231975.jpg";
import belezaImg from "../assets/images/maquiagem_luz_natural_1797993232827.jpg";

export const TENANT_IMAGES: Record<"pelicula" | "refrigeracao" | "beleza", string> = {
  pelicula: peliculaImg,
  refrigeracao: refrigeracaoImg,
  beleza: belezaImg,
};

export const TENANT_IMAGE_ALT: Record<"pelicula" | "refrigeracao" | "beleza", string> = {
  pelicula: "Ambiente residencial com película de controle solar em janela ampla em Belo Horizonte",
  refrigeracao: "Técnico inspecionando ar-condicionado split instalado em ambiente comercial limpo",
  beleza: "Estúdio de maquiagem com iluminação natural e acabamento minimalista",
};
