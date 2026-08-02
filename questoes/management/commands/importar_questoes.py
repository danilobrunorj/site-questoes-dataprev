import os
import re
import pdfplumber
from django.core.management.base import BaseCommand
from questoes.models import Assunto, Prova, Questao

class Command(BaseCommand):
    help = 'Extrai questões limpando rodapés, marcas d água e dados pessoais'

    def add_arguments(self, parser):
        parser.add_argument('diretorio_principal', type=str, help='Caminho para a pasta Dataprev')

    def handle(self, *args, **options):
        diretorio_principal = options['diretorio_principal']

        if not os.path.exists(diretorio_principal):
            self.stdout.write(self.style.ERROR(f'Diretório não encontrado: {diretorio_principal}'))
            return

        for nome_assunto in os.listdir(diretorio_principal):
            caminho_assunto = os.path.join(diretorio_principal, nome_assunto)

            if os.path.isdir(caminho_assunto):
                assunto, _ = Assunto.objects.get_or_create(nome=nome_assunto)
                self.stdout.write(self.style.NOTICE(f'\n--- Assunto: {nome_assunto} ---'))

                for arquivo in os.listdir(caminho_assunto):
                    if arquivo.lower().endswith('.pdf'):
                        caminho_pdf = os.path.join(caminho_assunto, arquivo)
                        titulo_prova = os.path.splitext(arquivo)[0]

                        texto_completo = ""
                        with pdfplumber.open(caminho_pdf) as pdf:
                            for pagina in pdf.pages:
                                txt = pagina.extract_text()
                                if txt:
                                    linhas_pag = txt.split('\n')
                                    linhas_filtradas = []
                                    for linha in linhas_pag:
                                        linha_up = linha.upper()
                                        if any(termo in linha_up for termo in [
                                            "ESTRATEGIACONCURSOS", "DATAPREV", "DANILO BRUNO", 
                                            "AULA 00", "EVANDRO DALLA", "WW.ESTRATEGIA", "www.estrategiaconcursos"
                                        ]) or re.search(r'\d{11}\s*-', linha):
                                            continue
                                        linhas_filtradas.append(linha)
                                    texto_completo += "\n".join(linhas_filtradas) + "\n"

                        blocos = re.split(r'\n\s*(\d{1,3})\.\s+', texto_completo)
                        total_questoes_pdf = 0

                        if len(blocos) > 1:
                            for i in range(1, len(blocos), 2):
                                num_str = blocos[i]
                                corpo = blocos[i+1] if (i+1) < len(blocos) else ""

                                try:
                                    num_int = int(num_str)
                                    if 1 <= num_int <= 150:
                                        tem_comentario = re.search(r'comentários?:?', corpo, flags=re.IGNORECASE)
                                        match_gab = re.search(r'gabarito[:\s]*([^\n]+)', corpo, flags=re.IGNORECASE)

                                        if tem_comentario or match_gab:
                                            texto_referencia = (titulo_prova + " " + corpo[:200]).upper()
                                            
                                            banca_bloco = "CESGRANRIO"
                                            if "FGV" in texto_referencia:
                                                banca_bloco = "FGV"
                                            elif "CEBRASPE" in texto_referencia or "CESPE" in texto_referencia:
                                                banca_bloco = "CEBRASPE"
                                            elif "FCC" in texto_referencia:
                                                banca_bloco = "FCC"
                                            elif "VUNESP" in texto_referencia:
                                                banca_bloco = "VUNESP"
                                            elif "AOCP" in texto_referencia:
                                                banca_bloco = "AOCP"

                                            prova_banca, _ = Prova.objects.get_or_create(
                                                titulo=f"{titulo_prova} - {banca_bloco}",
                                                defaults={'assunto': assunto, 'ano': 2026, 'banca': banca_bloco}
                                            )

                                            gabarito = match_gab.group(1).strip() if match_gab else "A"
                                            
                                            match_com = re.search(r'comentários?:?\s*(.*)', corpo, flags=re.DOTALL | re.IGNORECASE)
                                            if match_com:
                                                comentario = match_com.group(1).split('Gabarito:')[0].strip()
                                                enunciado_limpo = corpo[:match_com.start()].strip()
                                            else:
                                                comentario = "Comentário disponível no material."
                                                enunciado_limpo = corpo.strip()[:1000]

                                            # Extração inteligente das alternativas A, B, C, D, E
                                            alt_a = re.search(r'\n\s*a\)\s*(.+)', enunciado_limpo, flags=re.IGNORECASE)
                                            alt_b = re.search(r'\n\s*b\)\s*(.+)', enunciado_limpo, flags=re.IGNORECASE)
                                            alt_c = re.search(r'\n\s*c\)\s*(.+)', enunciado_limpo, flags=re.IGNORECASE)
                                            alt_d = re.search(r'\n\s*d\)\s*(.+)', enunciado_limpo, flags=re.IGNORECASE)
                                            alt_e = re.search(r'\n\s*e\)\s*(.+)', enunciado_limpo, flags=re.IGNORECASE)

                                            # VERIFICAÇÃO INTELIGENTE: Se houver alternativa A e B no texto, é Múltipla Escolha independente da banca!
                                            if alt_a and alt_b:
                                                a_val = alt_a.group(1).strip()
                                                b_val = alt_b.group(1).strip()
                                                c_val = alt_c.group(1).strip() if alt_c else ""
                                                d_val = alt_d.group(1).strip() if alt_d else ""
                                                e_val = alt_e.group(1).strip() if alt_e else ""
                                            else:
                                                # Caso contrário, trata como Certo / Errado puro
                                                a_val = "Certo"
                                                b_val = "Errado"
                                                c_val = ""
                                                d_val = ""
                                                e_val = ""

                                            Questao.objects.get_or_create(
                                                prova=prova_banca,
                                                numero=num_int,
                                                defaults={
                                                    'enunciado': enunciado_limpo[:1200],
                                                    'alternativa_a': a_val,
                                                    'alternativa_b': b_val,
                                                    'alternativa_c': c_val,
                                                    'alternativa_d': d_val,
                                                    'alternativa_e': e_val,
                                                    'gabarito': gabarito,
                                                    'comentario': comentario
                                                }
                                            )
                                            total_questoes_pdf += 1
                                except ValueError:
                                    continue

                        self.stdout.write(self.style.SUCCESS(f'  [+] {total_questoes_pdf} questões extraídas de: {titulo_prova}'))