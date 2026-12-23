"""Autocriacao gerada da mesma fonte da mae.

Declaracao nao e prova. Apelido, sobrenome distinto e email
declarado nao provam pessoa diferente. So id presente em
registro local verificavel, arquivo ou estrutura com ids
cadastrados, sem campo extra e com fonte conhecida exata,
lista solta e id embutido autodeclarado nao provam. Aprovacao
expressa registrada sempre, objeto estrito com aprovador
registrado distinto de criador e auditor, auditor diferente
e necessario mas nao suficiente, sensivel False nao libera
sem aprovacao. Impacto carrega a mesma regra da mae, conceito grave por radical vence escopo interno, roubar tabela interna trava, atualizar escala de folgas interna libera.
"""
import json, re, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
LIMITE_REPETICAO = 3
_TITULOS_PESSOA = {'advogada', 'advogado', 'dom', 'dona', 'dr', 'dra', 'engenheira', 'engenheiro', 'medica', 'medico', 'padre', 'pe', 'prof', 'professor', 'professora', 'senhor', 'senhora', 'sr', 'sra'}
_PAPEIS_PESSOA = {'analista', 'auditor', 'auditora', 'autor', 'autora', 'chefe', 'construtor', 'construtora', 'consultor', 'consultora', 'coordenador', 'coordenadora', 'criador', 'criadora', 'diretor', 'diretora', 'dono', 'especialista', 'gerente', 'gestor', 'gestora', 'presidente', 'responsavel', 'revisor', 'revisora', 'substituta', 'substituto', 'supervisor', 'supervisora', 'verificador', 'verificadora'}
_APELIDOS_PESSOA = {k: set(v) for k, v in {'ale': ['alessandra', 'alessandro', 'alex', 'alexandra', 'alexandre'], 'betina': ['roberta'], 'beto': ['alberto', 'bob', 'gilberto', 'humberto', 'roberto'], 'bia': ['beatriz'], 'bob': ['beto', 'robert', 'roberto'], 'caca': ['carla', 'carlos', 'carolina'], 'cadu': ['carlos', 'eduardo'], 'chica': ['francisca'], 'chico': ['francisco'], 'cida': ['aparecida'], 'cris': ['cristiane', 'cristiano', 'cristina', 'cristopher'], 'dani': ['daniel', 'daniela', 'daniele', 'danilo'], 'deco': ['andre'], 'dede': ['andre'], 'duda': ['eduarda', 'eduardo'], 'dudu': ['eduardo'], 'fefe': ['felipe', 'fernanda', 'fernando'], 'fer': ['fernanda', 'fernando'], 'gab': ['gabriel', 'gabriela'], 'gabi': ['gabriel', 'gabriela'], 'guga': ['gustavo'], 'gui': ['guilherme'], 'guto': ['augusto', 'gustavo'], 'jao': ['joao'], 'jo': ['joana', 'joao', 'joaquim', 'joe', 'john', 'jose'], 'joca': ['joao', 'joaquim'], 'joe': ['joao', 'john', 'johnny', 'jose', 'joseph'], 'john': ['joao', 'joe', 'johnny', 'jonathan'], 'johnny': ['joao', 'joe', 'john', 'jonathan'], 'ju': ['julia', 'juliana', 'julio'], 'junior': ['antonio', 'carlos', 'francisco', 'joao', 'jose'], 'kadu': ['carlos', 'eduardo'], 'kika': ['erica', 'francisca'], 'lala': ['lara', 'larissa', 'laura'], 'lena': ['helena', 'madalena'], 'leo': ['leandro', 'leonardo', 'leonora'], 'lipe': ['felipe', 'filipe'], 'lu': ['lucas', 'lucia', 'luciana', 'luis', 'luiz', 'luiza'], 'lulu': ['luciana', 'luis', 'luiza'], 'manu': ['emanuel', 'emanuela', 'manuel', 'manuela'], 'mari': ['maria', 'mariana', 'mary'], 'mary': ['mari', 'maria', 'mariana'], 'nanda': ['fernanda'], 'nando': ['fernando'], 'neto': ['antonio', 'ernesto'], 'pati': ['patricia'], 'paty': ['patricia'], 'pepe': ['jose', 'pedro'], 'pri': ['priscila', 'priscilla'], 'rafa': ['rafael', 'rafaela'], 'renan': ['renato'], 'tati': ['tatiana'], 'tete': ['teresa', 'tereza'], 'thi': ['thiago', 'tiago'], 'tico': ['francisco', 'roberto'], 'toin': ['antonio'], 'tonho': ['antonio'], 'tonico': ['antonio'], 'vic': ['victor', 'victoria', 'vitor'], 'vini': ['vinicius'], 'vivi': ['vivian', 'viviane'], 'xande': ['alexandre'], 'ze': ['jose'], 'zeca': ['jose'], 'zeze': ['jose']}.items()}
_SOBRENOMES_COMPLETOS = {'aguiar', 'almeida', 'almeirim', 'alve', 'andrade', 'araujo', 'asevedo', 'bandeira', 'bandeirante', 'barbosa', 'bareto', 'baro', 'batista', 'besera', 'borge', 'braga', 'brandao', 'brito', 'camargo', 'campo', 'cardoso', 'carvalho', 'castro', 'cavalcante', 'cavalcanti', 'coelho', 'coreia', 'costa', 'crus', 'cunha', 'danta', 'dias', 'duarte', 'esteve', 'faria', 'ferari', 'fereira', 'fernande', 'fonseca', 'fraga', 'freire', 'freita', 'gome', 'guerra', 'guimarae', 'lacerda', 'leite', 'lema', 'lima', 'lope', 'macedo', 'machado', 'magalhae', 'marque', 'martin', 'medeiro', 'melo', 'mende', 'mesquita', 'miranda', 'monteiro', 'montenegro', 'morae', 'moral', 'moreira', 'moura', 'nascimento', 'nogueira', 'oliveira', 'pacheco', 'parente', 'peixoto', 'pereira', 'perera', 'pinheiro', 'pinto', 'prado', 'queiro', 'queiroga', 'ramo', 'reis', 'resende', 'ribeiro', 'rios', 'rocha', 'rodrigo', 'rodrigue', 'sale', 'salgado', 'salva', 'sampaio', 'santo', 'santoro', 'sera', 'silva', 'silveira', 'siqueira', 'soar', 'sosa', 'sousa', 'souto', 'tavar', 'tavare', 'teixeira', 'valente', 'vasconcelo', 'veloso', 'viana', 'vieira', 'vilela', 'xavier'}
_SUFIXOS_SOBRENOME_COMPLETO = ('imento', 'amento', 'inhos', 'inhas', 'inho', 'inha', 'eiros', 'eiras', 'eiro', 'eira', 'ancas', 'ancos', 'anca', 'anco', 'elas', 'elos', 'ela', 'elo', 'anas', 'anos', 'ana', 'ano', 'ados', 'adas', 'ado', 'ada', 'edos', 'edas', 'edo', 'eda', 'osos', 'osas', 'oso', 'osa', 'idas', 'idos', 'ida', 'ido', 'ides', 'ide', 'alhos', 'alhas', 'alho', 'alha', 'acos', 'acas', 'aco', 'aca', 'aldos', 'aldas', 'aldo', 'alda', 'ins', 'ens', 'ons', 'ais', 'eis', 'ois', 'oes', 'aos', 'ao', 'az', 'ez', 'iz', 'oz', 'uz', 'al', 'ar', 'er', 'ir', 'or', 'ur', 'im', 'om', 'um', 'es', 'as', 'os', 'is', 'us', 'atas', 'atos', 'ata', 'ato', 'eirantes', 'eirante', 'enegro', 'enegra', 'irim', 'eto', 'eta', 'oga', 'ogo', 'ues', 'oros', 'oras', 'oro', 'ora', 'eros', 'eras', 'ero', 'era', 'aris', 'ari', 'aros', 'aras', 'aro', 'ara', 'in', 'a', 'o', 'e')
_PARES_SOBRENOMES_COMPLETOS_DISTINTOS = {('faria', 'farias'), ('martin', 'martins'), ('mello', 'melo')}
_SISTEMAS_REGISTRO_PESSOA = {'bing', 'bling', 'cartorio', 'datastorm', 'facebook', 'github', 'google', 'hubspot', 'instagram', 'linkedin', 'nyroh', 'olx', 'prefeitura', 'tiktok', 'vercel', 'whatsapp', 'youtube'}
_CABECAS_REGISTRO_PESSOA = {'base', 'cadastro', 'certidao', 'comercial', 'conta', 'crm', 'da', 'de', 'do', 'documento', 'em', 'equipe', 'federal', 'junta', 'na', 'no', 'oficial', 'pagina', 'painel', 'perfil', 'pessoa', 'pessoas', 'receita', 'registro', 'sistema', 'site'}
_FRASES_REGISTRO_PESSOA = {'bing', 'bling', 'cartorio', 'certidao junta comercial', 'consulta cnpj', 'consulta cnpj receita federal', 'crm datastorm', 'crm hubspot', 'datastorm', 'documento cartorio', 'documento prefeitura', 'facebook', 'github', 'google', 'google maps', 'hubspot', 'instagram', 'junta comercial', 'linkedin', 'meta business', 'nyroh', 'olx', 'pagina instagram', 'perfil instagram', 'perfil oficial instagram', 'prefeitura', 'receita federal', 'registro receita federal', 'sistema bling', 'sistema nyroh', 'tiktok', 'vercel', 'whatsapp', 'whatsapp business', 'youtube'}
_CAMPOS_IDENTIDADE_PESSOA = {'cadastro_id', 'e_mail', 'email', 'fonte', 'fonte_do_registro', 'fonte_registro', 'id', 'id_registrado', 'ids_cadastrados', 'ids_registrados', 'matricula', 'name', 'nome', 'nome_completo', 'origem_registro', 'registro', 'registro_fonte', 'registro_id', 'registro_local'}
_CAMPOS_REGISTRO_LOCAL = {'fonte', 'fonte_registro', 'ids', 'ids_cadastrados', 'ids_registrados', 'pessoas', 'registros'}
_CAMPOS_ENTRADA_REGISTRO = {'cadastro_id', 'e_mail', 'email', 'fonte', 'fonte_registro', 'id', 'id_registrado', 'matricula', 'name', 'nome', 'nome_completo', 'registro_id'}
_FRASES_REGISTRO_APROVACAO = {'aprovacao concedida', 'aprovacao concedida pelo responsavel', 'aprovacao confirmada', 'aprovacao homologada', 'aprovacao registrada', 'aprovacao valida', 'aprovacao vigente', 'aprovada pelo responsavel', 'aprovado pelo responsavel', 'ata', 'ata aprovada', 'ata assinada', 'ata assinada pelo responsavel', 'ata de aprovacao', 'ata de aprovacao sem reprovacao', 'ata de autorizacao', 'ata de consentimento', 'autorizacao confirmada', 'autorizacao registrada', 'consentimento confirmado', 'consentimento expresso', 'consentimento expresso registrado', 'consentimento registrado', 'decisao aprovada', 'decisao de aprovacao', 'decisao registrada', 'decisao registrada em ata', 'homologacao registrada', 'homologado', 'homologado pelo responsavel', 'registro aprovado', 'registro de aprovacao', 'registro de autorizacao', 'termo de aprovacao', 'termo de consentimento'}
_FRASES_MOTIVO_APROVACAO = {'aprovacao concedida', 'aprovacao concedida pelo responsavel', 'aprovacao registrada', 'aprovada', 'aprovada pelo responsavel', 'aprovado', 'aprovado pelo responsavel', 'aprovado sem ressalvas', 'ata assinada', 'ata assinada pelo responsavel', 'ata de aprovacao', 'ata de aprovacao sem reprovacao', 'autorizacao registrada', 'autorizada', 'autorizado', 'consentimento expresso', 'consentimento expresso registrado', 'consentimento registrado', 'decisao registrada', 'decisao registrada em ata', 'homologado', 'homologado pelo responsavel', 'prova conferida', 'prova relida', 'sem ressalvas', 'teste aprovado', 'teste aprovado e prova conferida', 'teste aprovado e prova relida', 'teste ok'}
_SOBRENOMES_COMPLETOS_REGISTRO = {'abe', 'abramov', 'adamczyk', 'adams', 'agafonov', 'aguiar', 'aguilar', 'ahmed', 'ahn', 'aksenov', 'akter', 'aleksandrov', 'alekseev', 'alexander', 'ali', 'allen', 'almeida', 'almeirim', 'alonso', 'alvarez', 'alves', 'amundsen', 'anders', 'andersen', 'anderson', 'ando', 'andrade', 'andre', 'andreas', 'andreassen', 'andreev', 'antonov', 'aoki', 'araujo', 'arkhipov', 'arnaud', 'arnold', 'arslan', 'arvidsson', 'aslan', 'austin', 'axelsson', 'aydin', 'azevedo', 'aziz', 'bae', 'bai', 'bailey', 'baker', 'bakken', 'bakker', 'bandeira', 'bandeirante', 'banerjee', 'bang', 'banks', 'baranov', 'barbier', 'barbieri', 'barbosa', 'barman', 'barnes', 'barreto', 'barrett', 'barros', 'batista', 'becker', 'beek', 'begum', 'bell', 'belov', 'belyaev', 'belyakov', 'bengtsson', 'bennett', 'berg', 'bergman', 'bergstrom', 'bernard', 'bertrand', 'bezerra', 'bhattacharya', 'bishop', 'biswas', 'bjork', 'black', 'blanc', 'blanchard', 'blanco', 'blom', 'blomqvist', 'boer', 'bogdanov', 'bondar', 'bondarenko', 'bonnet', 'borges', 'borisov', 'bos', 'bose', 'bowman', 'boyd', 'boyer', 'boyle', 'braga', 'braganca', 'brandao', 'braun', 'brewer', 'brito', 'broek', 'brooks', 'brouwer', 'brown', 'browne', 'bruijn', 'bruin', 'brun', 'brunet', 'bruno', 'bryant', 'bui', 'burke', 'burns', 'burton', 'butler', 'bykov', 'cabrera', 'cai', 'camargo', 'campbell', 'campelo', 'campos', 'can', 'cano', 'cao', 'cardoso', 'carlson', 'carpentier', 'carr', 'carter', 'caruso', 'carvalho', 'castillo', 'castro', 'cavalcante', 'cavalcanti', 'celik', 'cetin', 'ceu', 'cha', 'chai', 'chakraborty', 'chang', 'charalambous', 'chatterjee', 'chen', 'cheng', 'chernov', 'chevalier', 'chiba', 'cho', 'choi', 'choudhury', 'christensen', 'christodoulou', 'christou', 'claes', 'clark', 'clarke', 'clausen', 'clement', 'coelho', 'cohen', 'cole', 'coleman', 'colin', 'collins', 'constantinou', 'conte', 'conti', 'cook', 'cooper', 'coppola', 'correa', 'correia', 'cortes', 'costa', 'costela', 'cox', 'crawford', 'cruz', 'cui', 'cunha', 'curtis', 'dabrowski', 'dahl', 'dam', 'dang', 'dangelo', 'daniels', 'danielsson', 'dantas', 'das', 'david', 'davidson', 'davies', 'davis', 'davydov', 'day', 'de', 'dean', 'dekker', 'delgado', 'demetriou', 'demir', 'den', 'deng', 'denis', 'der', 'devi', 'dey', 'dias', 'diaz', 'diez', 'dijkstra', 'dimitriou', 'ding', 'dixon', 'dmitriev', 'do', 'dogan', 'dominguez', 'dong', 'douglas', 'doyle', 'drozdov', 'duan', 'duarte', 'dubois', 'dudek', 'dufour', 'dumas', 'dumont', 'dunn', 'duong', 'dupont', 'durand', 'dutta', 'duval', 'edwards', 'efremov', 'egorov', 'eide', 'eklund', 'eliseev', 'ellis', 'emelyanov', 'endo', 'engstrom', 'erdogan', 'eriksen', 'eriksson', 'ermakov', 'esteves', 'evangelou', 'evans', 'evdokimov', 'fabri', 'fan', 'fang', 'farhana', 'faria', 'farias', 'farouk', 'fatema', 'faure', 'fedorov', 'fedoseev', 'feng', 'ferguson', 'fernandes', 'fernandez', 'ferrara', 'ferrari', 'ferreira', 'ferreiro', 'ferretti', 'filatov', 'filippov', 'fischer', 'fisher', 'fitzgerald', 'flores', 'fonseca', 'fontaine', 'fontana', 'ford', 'forsberg', 'foster', 'fournier', 'fowler', 'fox', 'foz', 'fraga', 'francois', 'frank', 'franklin', 'fransson', 'fredriksen', 'fredriksson', 'freeman', 'freire', 'freitas', 'friedman', 'frolov', 'fu', 'fuchs', 'fujii', 'fujimoto', 'fujita', 'fujiwara', 'fukuda', 'fuller', 'furukawa', 'galkin', 'galli', 'gallo', 'gao', 'garcia', 'gardner', 'garnier', 'garrett', 'garrido', 'gauthier', 'gautier', 'gavrilov', 'gentile', 'george', 'georgiou', 'gerard', 'gerasimov', 'ghosh', 'gibson', 'gilbert', 'giordano', 'girard', 'goldstein', 'gomes', 'gomez', 'gong', 'gonzales', 'gonzalez', 'goossens', 'gorbachev', 'gorbunov', 'gordon', 'gorshkov', 'gorski', 'goto', 'graaf', 'grabowski', 'graham', 'gray', 'greco', 'green', 'greene', 'greer', 'griffin', 'grigoriev', 'groot', 'gu', 'guerin', 'guerra', 'guerrero', 'guimaraes', 'gundersen', 'gunnarsson', 'guo', 'gupta', 'gusev', 'gustafsson', 'gutierrez', 'guzman', 'ha', 'haan', 'habib', 'haddad', 'hagen', 'hakansson', 'haldar', 'hale', 'hall', 'halvorsen', 'hamada', 'hamilton', 'han', 'hansen', 'hanson', 'hansson', 'hara', 'harada', 'harper', 'harris', 'harrison', 'harvey', 'hasegawa', 'hashimoto', 'hasina', 'hassan', 'haugen', 'hawkins', 'hayashi', 'hayes', 'he', 'heijden', 'henderson', 'hendriks', 'henriksen', 'henriksson', 'henry', 'hernandez', 'herrera', 'heuvel', 'hicks', 'hill', 'ho', 'hoang', 'hoekstra', 'hoffman', 'hoffmann', 'hofmann', 'holland', 'holmes', 'hong', 'hopkins', 'hossain', 'hou', 'howard', 'howell', 'hu', 'huang', 'hughes', 'huisman', 'hunt', 'hunter', 'hussein', 'huynh', 'hwang', 'ibrahim', 'ichikawa', 'iglesias', 'ignatiev', 'ignatov', 'ikeda', 'ilyin', 'imai', 'inoue', 'ioannou', 'isaev', 'isakov', 'ishida', 'ishii', 'ishikawa', 'islam', 'ito', 'ivanov', 'iversen', 'jackson', 'jacobs', 'jacobsen', 'jakobsen', 'jakobsson', 'jakubowski', 'james', 'jang', 'jankowski', 'jansen', 'janssen', 'jansson', 'jasinski', 'jean', 'jenkins', 'jensen', 'ji', 'jia', 'jiang', 'jimenez', 'jin', 'johannessen', 'johansen', 'johnsen', 'johnson', 'johnston', 'joly', 'jong', 'jonsson', 'jordan', 'jorgensen', 'kabanov', 'kaiser', 'kalashnikov', 'kamel', 'kaneko', 'kang', 'kapustin', 'kara', 'karlsen', 'karlsson', 'karpov', 'kato', 'katz', 'kaur', 'kaya', 'keller', 'kelley', 'kelly', 'kennedy', 'khaleda', 'khalil', 'khan', 'kharchenko', 'kharitonov', 'khatun', 'khokhlov', 'khoury', 'kikuchi', 'kilic', 'kim', 'kimura', 'king', 'kinoshita', 'kirillov', 'kiselev', 'klein', 'klymenko', 'knutsen', 'knyazev', 'ko', 'kobayashi', 'koc', 'koch', 'kojima', 'kok', 'komarov', 'kondo', 'kono', 'kopylov', 'korkmaz', 'korolev', 'koshelev', 'koster', 'kostin', 'kotov', 'kovalchuk', 'kovalenko', 'kovalev', 'kowalczyk', 'kowalski', 'kozlov', 'kozlowski', 'kravchenko', 'kravchuk', 'krawczyk', 'kristiansen', 'kruger', 'krylov', 'kryukov', 'kubo', 'kudo', 'kudryavtsev', 'kulagin', 'kulakov', 'kulikov', 'kumar', 'kurt', 'kuzmin', 'kuznetsov', 'kwak', 'kwon', 'kyriacou', 'lacerda', 'lai', 'lambert', 'lang', 'lange', 'lapin', 'larionov', 'larsen', 'larson', 'larsson', 'laurent', 'lawson', 'le', 'lebedev', 'lee', 'leeuwen', 'lefebvre', 'legendre', 'lehmann', 'lei', 'leite', 'lema', 'lemoine', 'leone', 'leroux', 'leroy', 'levchenko', 'levi', 'levy', 'lewandowski', 'lewis', 'li', 'liang', 'liao', 'lie', 'lim', 'lima', 'lin', 'lindberg', 'linden', 'lindgren', 'lindqvist', 'lindstrom', 'little', 'liu', 'lobanov', 'loginov', 'loizou', 'lombardi', 'lombardo', 'long', 'longo', 'lopes', 'lopez', 'lozano', 'lu', 'lua', 'luca', 'lucas', 'lund', 'lundberg', 'lundgren', 'lundin', 'lundqvist', 'luo', 'luz', 'luzin', 'ly', 'lynch', 'lyons', 'lysenko', 'maas', 'macedo', 'machado', 'maeda', 'maes', 'magalhaes', 'magnusson', 'mahmoud', 'makarov', 'maksimov', 'mancini', 'mansour', 'mar', 'marchand', 'marchenko', 'marchetti', 'mariani', 'marie', 'marin', 'marini', 'marino', 'markov', 'marques', 'marshall', 'martin', 'martinelli', 'martinez', 'martini', 'martins', 'martinsen', 'martynov', 'maruyama', 'maslov', 'mason', 'masson', 'masuda', 'mathieu', 'matsuda', 'matsui', 'matsumoto', 'matsuo', 'mattsson', 'matveev', 'may', 'mazur', 'mccoy', 'mcdonald', 'mcdonnell', 'medeiros', 'medina', 'medvedev', 'meer', 'meier', 'meijer', 'mel', 'mello', 'melo', 'mendes', 'mendez', 'mendoza', 'meng', 'mercier', 'mertens', 'mesquita', 'meunier', 'meyer', 'michael', 'michalak', 'michel', 'mikhailov', 'mikheev', 'mills', 'miranda', 'mironov', 'mitchell', 'miura', 'miyamoto', 'miyazaki', 'mo', 'moen', 'mohamed', 'moiseev', 'molchanov', 'molina', 'mondal', 'monteiro', 'montenegro', 'montgomery', 'moon', 'moore', 'moraes', 'morais', 'moral', 'morales', 'moreau', 'moreira', 'morel', 'moreno', 'moretti', 'moretto', 'morgan', 'mori', 'morin', 'morita', 'morozov', 'morris', 'morrison', 'moura', 'mourao', 'mukherjee', 'mukhin', 'mulder', 'muller', 'munoz', 'murakami', 'murata', 'muraviev', 'murphy', 'murray', 'myers', 'nader', 'nakagawa', 'nakajima', 'nakamura', 'nakano', 'nakayama', 'nam', 'nascimento', 'nasrin', 'nasser', 'nath', 'naumov', 'navarro', 'nazaro', 'nazma', 'nekrasov', 'nelson', 'nesterov', 'neumann', 'newman', 'ngo', 'nguyen', 'nichols', 'nicolaou', 'nicolas', 'nikitin', 'nikolaev', 'nilsen', 'nilsson', 'nishimura', 'noel', 'noguchi', 'nogueira', 'nomura', 'noskov', 'nowak', 'nowakowski', 'nunez', 'nyberg', 'obrien', 'oconnor', 'ogawa', 'oh', 'okada', 'okamoto', 'oliinyk', 'oliveira', 'oliver', 'olofsson', 'olsen', 'olson', 'olsson', 'omar', 'oneill', 'onishi', 'ono', 'orekhov', 'orlov', 'ortega', 'ortiz', 'osipov', 'ostrowski', 'osullivan', 'ota', 'otsuka', 'ovchinnikov', 'owens', 'ozdemir', 'ozkan', 'ozturk', 'pacheco', 'pakhomov', 'palmer', 'pan', 'panagiotou', 'panfilov', 'panov', 'papadakis', 'papadopoulos', 'parente', 'parenti', 'parisi', 'park', 'parker', 'parvin', 'patel', 'patterson', 'paul', 'paulsen', 'pauwels', 'pavlenko', 'pavlov', 'pawlak', 'pawlowski', 'payne', 'paz', 'pearson', 'pedersen', 'peeters', 'peixoto', 'pena', 'peng', 'pereira', 'pereiro', 'perera', 'perez', 'perrin', 'perry', 'persson', 'peters', 'peterson', 'petit', 'petrenko', 'petrov', 'pettersen', 'pettersson', 'pham', 'phan', 'phillips', 'pierce', 'pierre', 'pietrzak', 'pinheiro', 'pintado', 'pinto', 'piotrowski', 'polat', 'polishchuk', 'polyakov', 'popov', 'porter', 'potapov', 'powell', 'prado', 'price', 'prieto', 'prins', 'prokhorov', 'qian', 'qin', 'qiu', 'queiroga', 'queiroz', 'rahman', 'ramirez', 'ramos', 'razia', 'reed', 'reid', 'reis', 'ren', 'renard', 'resende', 'rey', 'reyes', 'reynolds', 'ribeiro', 'ricci', 'rice', 'richard', 'richardson', 'richter', 'rinaldi', 'rio', 'rios', 'rivera', 'rizzo', 'robert', 'roberts', 'robertson', 'robin', 'robinson', 'rocha', 'roche', 'rochedo', 'rodionov', 'rodrigo', 'rodrigues', 'rodriguez', 'roger', 'rogers', 'rogov', 'rokeya', 'rolland', 'romanov', 'romero', 'rose', 'rosenberg', 'ross', 'rossi', 'rousseau', 'roussel', 'roux', 'roy', 'rua', 'rubio', 'rudenko', 'ruiz', 'russell', 'russo', 'rutkowski', 'ryan', 'rybakov', 'saad', 'sadowski', 'safonov', 'saha', 'sahin', 'saito', 'sakai', 'sakamoto', 'sal', 'salazar', 'saleh', 'salem', 'sales', 'salgado', 'salma', 'salva', 'samir', 'sampaio', 'samuelsson', 'sanchez', 'sandberg', 'sanders', 'sandoval', 'sano', 'santana', 'santiago', 'santis', 'santoro', 'santos', 'sanz', 'sarkar', 'sasaki', 'sato', 'savchenko', 'savelyev', 'savin', 'schmidt', 'schmitt', 'schneider', 'scholten', 'schroder', 'schulz', 'schwartz', 'schwarz', 'scott', 'sedov', 'seleznev', 'semenov', 'sen', 'seo', 'sequeira', 'sergeev', 'serra', 'serrano', 'shahina', 'shapiro', 'shapoval', 'sharma', 'sharmin', 'shaw', 'shestakov', 'shevcenko', 'shevchuk', 'shi', 'shibata', 'shilov', 'shimada', 'shimizu', 'shin', 'shirin', 'shubin', 'sidorov', 'silva', 'silverman', 'sim', 'simmons', 'simon', 'simpson', 'sims', 'simsek', 'singh', 'siqueira', 'sjoberg', 'smet', 'smirnov', 'smit', 'smith', 'smits', 'smyth', 'snyder', 'soares', 'soderberg', 'sokolov', 'sol', 'solberg', 'soloviev', 'song', 'sorensen', 'sorokin', 'sosa', 'soto', 'sousa', 'souto', 'souza', 'spencer', 'stefanski', 'stein', 'stepanov', 'stephens', 'stevens', 'stewart', 'stone', 'strand', 'stromberg', 'stylianou', 'su', 'suarez', 'sugimoto', 'sugiyama', 'sullivan', 'sultana', 'sun', 'suvorov', 'suzuki', 'svensson', 'szewczyk', 'szymanska', 'takada', 'takagi', 'takahashi', 'takeda', 'takeuchi', 'tamura', 'tan', 'tanaka', 'tang', 'taniguchi', 'tao', 'tarasov', 'tarek', 'taslima', 'tavares', 'taylor', 'teixeira', 'terentiev', 'terry', 'thomas', 'thompson', 'tian', 'tikhonov', 'titov', 'tkachenko', 'tkachuk', 'tomaszewski', 'torres', 'tran', 'tretyakov', 'trofimov', 'tucker', 'turner', 'uchida', 'ueda', 'ueno', 'valdez', 'valente', 'valenti', 'van', 'vargas', 'vasconcelos', 'vasiliev', 'vasiliou', 'vasquez', 'vasylenko', 'vazquez', 'veen', 'veloso', 'verhoeven', 'verma', 'vermeulen', 'viana', 'vieira', 'vilela', 'villa', 'vincent', 'vinogradov', 'visser', 'vitale', 'vladimirov', 'vlasov', 'vliet', 'vo', 'vogel', 'volkov', 'vorobiev', 'voronov', 'vorontsov', 'vos', 'vries', 'vu', 'wada', 'wael', 'wagner', 'walczak', 'walker', 'wallace', 'wallin', 'walsh', 'wan', 'wang', 'ward', 'warren', 'washington', 'watanabe', 'watson', 'weaver', 'webb', 'weber', 'wei', 'weiss', 'welch', 'wells', 'wen', 'werner', 'west', 'wheeler', 'white', 'whiting', 'wieczorek', 'wiklund', 'willems', 'williamson', 'wilson', 'wisniewski', 'wit', 'witkowski', 'wojcik', 'wolf', 'wong', 'wood', 'woods', 'wouters', 'wozniak', 'wright', 'wrightson', 'wroblewski', 'wu', 'xavier', 'xia', 'xiao', 'xie', 'xiong', 'xu', 'xue', 'yadav', 'yakovlev', 'yamada', 'yamaguchi', 'yamamoto', 'yamashita', 'yamazaki', 'yan', 'yang', 'yavuz', 'ye', 'yildirim', 'yildiz', 'yilmaz', 'yin', 'yokoyama', 'yoon', 'yoshida', 'young', 'youssef', 'yu', 'yuan', 'yudin', 'zahn', 'zakharov', 'zalewski', 'zawadzki', 'zeng', 'zhang', 'zhdanov', 'zheng', 'zhong', 'zhou', 'zhu', 'zhukov', 'zielinska', 'zimin', 'zimmermann', 'zou', 'zuev'}
_VARIANTES_SOBRENOME_PROVADAS = {('sousa', 'souza')}
_APELIDOS_COLADOS_EMAIL = {'ale', 'ana', 'andre', 'antonio', 'aparecida', 'augusto', 'beatriz', 'betina', 'beto', 'bia', 'bibi', 'bob', 'bruno', 'caca', 'cadu', 'carlos', 'chica', 'chico', 'cida', 'cris', 'cristina', 'dani', 'deco', 'dede', 'duda', 'dudu', 'eduarda', 'eduardo', 'fefe', 'felipe', 'fer', 'fernanda', 'fernando', 'francisca', 'francisco', 'gab', 'gabi', 'gabriel', 'gabriela', 'guga', 'gui', 'guilherme', 'gustavo', 'guto', 'helena', 'jao', 'jo', 'joao', 'joca', 'joe', 'john', 'johnny', 'jose', 'ju', 'julia', 'juliana', 'junior', 'kadu', 'kika', 'lala', 'lena', 'leo', 'leonardo', 'lipe', 'lu', 'lucas', 'lulu', 'madalena', 'manu', 'manuel', 'manuela', 'marcos', 'mari', 'maria', 'mariana', 'mary', 'nanda', 'nando', 'neto', 'pati', 'patricia', 'paty', 'paulo', 'pedro', 'pepe', 'pri', 'priscila', 'rafa', 'rafael', 'rafaela', 'renan', 'roberto', 'tati', 'tatiana', 'teresa', 'tereza', 'tete', 'thi', 'thiago', 'tiago', 'tico', 'toin', 'tonho', 'tonico', 'vic', 'victor', 'vini', 'vinicius', 'vitor', 'vivi', 'viviane', 'xande', 'ze', 'zeca', 'zeze'}
SENSIVEIS = {'acordo', 'apagar', 'assinatura', 'cliente', 'cobranca', 'cobrar', 'compra', 'comprar', 'contrato', 'custo', 'debitar', 'deletar', 'despesa', 'dinheiro', 'disparar', 'disparo', 'enviar', 'escopo', 'excluir', 'fechar', 'gastar', 'gasto', 'investimento', 'investir', 'mandar', 'mensagem', 'negocio', 'orcamento', 'pagamento', 'pagar', 'pix', 'postar', 'preco', 'promessa', 'prometer', 'publicar', 'reembolso', 'remover', 'transferir', 'valor', 'venda', 'vender'}
_RADICAIS_SENSIVEIS = {'apagar': ('apag', 'delet', 'exclu', 'remov'), 'enviar': ('envi', 'mand', 'dispar', 'publi', 'post', 'anunci'), 'fechar': ('fech', 'vend', 'promet', 'promess', 'assin', 'negoci', 'contrat', 'precific'), 'gastar': ('gast', 'pag', 'compr', 'cobr', 'invest', 'invist', 'debit', 'transfer', 'reembols', 'custe', 'orcament', 'inadimplen')}
_EXATOS_SENSIVEIS = {k: set(v) for k, v in {'apagar': [], 'enviar': ['mensagem'], 'fechar': ['acordo', 'cliente', 'contrato', 'escopo', 'negocio', 'preco'], 'gastar': ['custo', 'despesa', 'dinheiro', 'pix', 'valor']}.items()}
_SUFIXOS_COMPOSTO = {'apagar': ('apagar', 'apagado', 'apagada', 'deletar', 'deletado', 'deletada', 'excluir', 'excluido', 'excluida', 'remover', 'removido', 'removida'), 'enviar': ('enviar', 'enviado', 'enviada', 'mandar', 'mandado', 'mandada', 'disparar', 'disparado', 'disparada', 'publicar', 'publicado', 'publicada', 'postar', 'postado', 'postada'), 'fechar': ('fechar', 'fechado', 'fechada', 'vender', 'vendido', 'vendida', 'assinar', 'assinado', 'assinada'), 'gastar': ('pagar', 'pago', 'paga', 'comprar', 'comprado', 'comprada', 'cobrar', 'cobrado', 'cobrada', 'gastar', 'gasto', 'investir', 'investido', 'debitar', 'debitado', 'transferir', 'transferido')}
_NAO_SENSIVEL_EXATO = {'anuncio', 'posto', 'publico'}
_NAO_SENSIVEL_PREFIXO = ('pagina', 'publicid', 'publicit', 'exclusiv', 'disparidad', 'disparat', 'fechadura', 'apagador', 'mandato', 'mandioca', 'mandamento', 'cobertura', 'gastr', 'assinal', 'vendaval', 'envidrac', 'compreend', 'compreens', 'compriment', 'comprid', 'compromiss', 'compromet', 'comprova', 'postura', 'postal', 'posterior', 'posterg', 'contratempo')
_TOKENS_IMPACTO_LEGITIMO = {'acervo', 'acordada', 'acordado', 'acordando', 'acordar', 'agenda', 'agente', 'alta', 'alto', 'alvo', 'analisada', 'analisado', 'analisando', 'analisar', 'analise', 'anuncio', 'apostila', 'apresentacao', 'aprimorada', 'aprimorado', 'aprimorando', 'aprimorar', 'arquivada', 'arquivado', 'arquivando', 'arquivar', 'arquivo', 'assinalada', 'assinalado', 'assinalando', 'assinalar', 'ata', 'atendimento', 'atualizacao', 'atualizada', 'atualizado', 'atualizando', 'atualizar', 'auditada', 'auditado', 'auditando', 'auditar', 'baixa', 'baixo', 'base', 'biblioteca', 'cadastro', 'caderno', 'calculada', 'calculado', 'calculando', 'calcular', 'calculo', 'calendario', 'campanha', 'cartilha', 'catalogada', 'catalogado', 'catalogando', 'catalogar', 'catalogo', 'checklist', 'classificacao', 'classificada', 'classificado', 'classificando', 'classificar', 'cobertura', 'codigo', 'comando', 'compilada', 'compilado', 'compilando', 'compilar', 'completada', 'completado', 'completando', 'completar', 'compreendendo', 'compreender', 'compreendida', 'compreendido', 'compromisso', 'comprovada', 'comprovado', 'comprovando', 'comprovante', 'comprovar', 'conferencia', 'conferida', 'conferido', 'conferindo', 'conferir', 'consolidada', 'consolidado', 'consolidando', 'consolidar', 'contada', 'contado', 'contando', 'contar', 'conteudo', 'contratempo', 'copy', 'correcao', 'corrigida', 'corrigido', 'corrigindo', 'corrigir', 'criacao', 'criada', 'criado', 'criando', 'criar', 'cronograma', 'dado', 'dashboard', 'decisao', 'definida', 'definido', 'definindo', 'definir', 'demanda', 'desenhada', 'desenhado', 'desenhando', 'desenhar', 'desenho', 'detalhada', 'detalhado', 'detalhando', 'detalhar', 'detalhe', 'diagramada', 'diagramado', 'diagramando', 'diagramar', 'diaria', 'diario', 'digitalizada', 'digitalizado', 'digitalizando', 'digitalizar', 'diretriz', 'disparidade', 'documentacao', 'documentada', 'documentado', 'documentando', 'documentar', 'documento', 'editada', 'editado', 'editando', 'editar', 'elaborada', 'elaborado', 'elaborando', 'elaborar', 'email', 'equipe', 'erro', 'escala', 'estatuto', 'estudada', 'estudado', 'estudando', 'estudar', 'exclusiva', 'exclusivo', 'expandida', 'expandido', 'expandindo', 'expandir', 'experiencia', 'fila', 'fluxo', 'fluxograma', 'fonte', 'formatada', 'formatado', 'formatando', 'formatar', 'formulario', 'funil', 'guia', 'historico', 'identidade', 'ilustrada', 'ilustrado', 'ilustrando', 'ilustrar', 'indexada', 'indexado', 'indexando', 'indexar', 'indice', 'inspecionada', 'inspecionado', 'inspecionando', 'inspecionar', 'instrucao', 'interna', 'interno', 'inventario', 'leitura', 'lendo', 'ler', 'lida', 'lido', 'lista', 'listada', 'listado', 'listando', 'listar', 'manual', 'mapa', 'mapeada', 'mapeado', 'mapeando', 'mapear', 'marca', 'matriz', 'medicao', 'medida', 'medido', 'medindo', 'medir', 'melhorada', 'melhorado', 'melhorando', 'melhorar', 'melhoria', 'mensal', 'metrica', 'minuta', 'modelo', 'monitorada', 'monitorado', 'monitoramento', 'monitorando', 'monitorar', 'montada', 'montado', 'montando', 'montar', 'mural', 'norma', 'nota', 'nova', 'novo', 'operacao', 'organizacao', 'organizada', 'organizado', 'organizando', 'organizar', 'organograma', 'orientacao', 'otimizada', 'otimizado', 'otimizando', 'otimizar', 'padronizada', 'padronizado', 'padronizando', 'padronizar', 'pagina', 'painel', 'pasta', 'pauta', 'pendencia', 'pesquisa', 'pesquisada', 'pesquisado', 'pesquisando', 'pesquisar', 'planejada', 'planejado', 'planejamento', 'planejando', 'planejar', 'planilha', 'politica', 'postergada', 'postergado', 'postergando', 'postergar', 'posto', 'prazo', 'preenchendo', 'preencher', 'preenchida', 'preenchido', 'preparacao', 'preparada', 'preparado', 'preparando', 'preparar', 'priorizacao', 'priorizada', 'priorizado', 'priorizando', 'priorizar', 'problema', 'procedimento', 'processo', 'protocolo', 'publicidade', 'publico', 'quadro', 'qualidade', 'quebrada', 'quebrado', 'rascunhada', 'rascunhado', 'rascunhando', 'rascunhar', 'rascunho', 'redigida', 'redigido', 'redigindo', 'redigir', 'reestruturada', 'reestruturado', 'reestruturando', 'reestruturar', 'regimento', 'registrada', 'registrado', 'registrando', 'registrar', 'registro', 'regulamento', 'relatorio', 'repositorio', 'resultado', 'resumida', 'resumido', 'resumindo', 'resumir', 'resumo', 'reuniao', 'revisada', 'revisado', 'revisando', 'revisao', 'revisar', 'risco', 'roteiro', 'rotina', 'semanal', 'simplificada', 'simplificado', 'simplificando', 'simplificar', 'sistema', 'template', 'testada', 'testado', 'testando', 'testar', 'teste', 'texto', 'trabalho', 'tracking', 'traduzida', 'traduzido', 'traduzindo', 'traduzir', 'transcrevendo', 'transcrever', 'transcrevida', 'transcrevido', 'treinada', 'treinado', 'treinamento', 'treinando', 'treinar', 'tutorial', 'validada', 'validado', 'validando', 'validar', 'valorizada', 'valorizado', 'valorizando', 'valorizar', 'venda', 'versionada', 'versionado', 'versionando', 'versionar', 'video'}
_OBJETOS_INTERNOS_IMPACTO = {'analise', 'atualizacao', 'calculo', 'checklist', 'classificacao', 'cobertura', 'compromisso', 'comprovante', 'conferencia', 'contratempo', 'correcao', 'criacao', 'dashboard', 'decisao', 'demanda', 'disparidade', 'documentacao', 'documento', 'equipe', 'erro', 'fila', 'leitura', 'lista', 'matriz', 'medicao', 'melhoria', 'metrica', 'monitoramento', 'operacao', 'organizacao', 'painel', 'pendencia', 'pesquisa', 'planejamento', 'prazo', 'preparacao', 'priorizacao', 'problema', 'processo', 'qualidade', 'rascunho', 'registro', 'relatorio', 'resultado', 'reuniao', 'revisao', 'risco', 'roteiro', 'rotina', 'teste', 'trabalho', 'tracking', 'treinamento'}
_OBJETOS_FRONTEIRA_IMPACTO = {'acervo', 'agenda', 'agente', 'alvo', 'anuncio', 'apostila', 'apresentacao', 'arquivo', 'ata', 'atendimento', 'base', 'biblioteca', 'cadastro', 'caderno', 'calendario', 'campanha', 'cartilha', 'catalogo', 'codigo', 'comando', 'conteudo', 'copy', 'cronograma', 'dado', 'desenho', 'diretriz', 'email', 'escala', 'estatuto', 'experiencia', 'fluxo', 'fluxograma', 'fonte', 'formulario', 'funil', 'guia', 'historico', 'identidade', 'indice', 'instrucao', 'inventario', 'manual', 'mapa', 'marca', 'minuta', 'modelo', 'mural', 'norma', 'nota', 'organograma', 'orientacao', 'pagina', 'pasta', 'pauta', 'planilha', 'politica', 'posto', 'procedimento', 'protocolo', 'publicidade', 'publico', 'quadro', 'regimento', 'regulamento', 'repositorio', 'resumo', 'sistema', 'template', 'texto', 'tutorial', 'video'}
_OBJETOS_EQUIPE_IMPACTO = {'acervo', 'agenda', 'apostila', 'apresentacao', 'arquivo', 'ata', 'biblioteca', 'cadastro', 'caderno', 'calendario', 'cartilha', 'catalogo', 'codigo', 'cronograma', 'dado', 'desenho', 'diretriz', 'escala', 'estatuto', 'fluxo', 'fluxograma', 'formulario', 'guia', 'indice', 'instrucao', 'inventario', 'manual', 'mapa', 'minuta', 'modelo', 'mural', 'norma', 'nota', 'organograma', 'orientacao', 'pasta', 'pauta', 'planilha', 'politica', 'procedimento', 'protocolo', 'quadro', 'regimento', 'regulamento', 'repositorio', 'resumo', 'template', 'texto', 'treinamento', 'tutorial'}
_MODIFICADORES_IMPACTO = {'alta', 'alto', 'baixa', 'baixo', 'detalhada', 'detalhado', 'diaria', 'diario', 'exclusiva', 'exclusivo', 'interna', 'interno', 'mensal', 'nova', 'novo', 'quebrada', 'quebrado', 'semanal'}
_VERBOS_LEITURA_IMPACTO = {'analisar', 'calcular', 'classificar', 'compreender', 'comprovar', 'conferir', 'contar', 'estudar', 'ler', 'listar', 'mapear', 'medir', 'monitorar', 'pesquisar', 'planejar', 'resumir', 'revisar', 'testar'}
_VERBOS_MUTACAO_IMPACTO = {'acordar', 'aprimorar', 'arquivar', 'assinalar', 'atualizar', 'auditar', 'catalogar', 'compilar', 'completar', 'consolidar', 'corrigir', 'criar', 'definir', 'desenhar', 'detalhar', 'diagramar', 'digitalizar', 'documentar', 'editar', 'elaborar', 'expandir', 'formatar', 'ilustrar', 'indexar', 'inspecionar', 'melhorar', 'montar', 'organizar', 'otimizar', 'padronizar', 'postergar', 'preencher', 'preparar', 'priorizar', 'rascunhar', 'redigir', 'reestruturar', 'registrar', 'simplificar', 'traduzir', 'transcrever', 'treinar', 'validar', 'valorizar', 'versionar'}
_FORMAS_VERBO_IMPACTO = {'acordada': 'acordar', 'acordado': 'acordar', 'acordando': 'acordar', 'acordar': 'acordar', 'analisada': 'analisar', 'analisado': 'analisar', 'analisando': 'analisar', 'analisar': 'analisar', 'aprimorada': 'aprimorar', 'aprimorado': 'aprimorar', 'aprimorando': 'aprimorar', 'aprimorar': 'aprimorar', 'arquivada': 'arquivar', 'arquivado': 'arquivar', 'arquivando': 'arquivar', 'arquivar': 'arquivar', 'assinalada': 'assinalar', 'assinalado': 'assinalar', 'assinalando': 'assinalar', 'assinalar': 'assinalar', 'atualizada': 'atualizar', 'atualizado': 'atualizar', 'atualizando': 'atualizar', 'atualizar': 'atualizar', 'auditada': 'auditar', 'auditado': 'auditar', 'auditando': 'auditar', 'auditar': 'auditar', 'calculada': 'calcular', 'calculado': 'calcular', 'calculando': 'calcular', 'calcular': 'calcular', 'catalogada': 'catalogar', 'catalogado': 'catalogar', 'catalogando': 'catalogar', 'catalogar': 'catalogar', 'classificada': 'classificar', 'classificado': 'classificar', 'classificando': 'classificar', 'classificar': 'classificar', 'compilada': 'compilar', 'compilado': 'compilar', 'compilando': 'compilar', 'compilar': 'compilar', 'completada': 'completar', 'completado': 'completar', 'completando': 'completar', 'completar': 'completar', 'compreendendo': 'compreender', 'compreender': 'compreender', 'compreendida': 'compreender', 'compreendido': 'compreender', 'comprovada': 'comprovar', 'comprovado': 'comprovar', 'comprovando': 'comprovar', 'comprovar': 'comprovar', 'conferida': 'conferir', 'conferido': 'conferir', 'conferindo': 'conferir', 'conferir': 'conferir', 'consolidada': 'consolidar', 'consolidado': 'consolidar', 'consolidando': 'consolidar', 'consolidar': 'consolidar', 'contada': 'contar', 'contado': 'contar', 'contando': 'contar', 'contar': 'contar', 'corrigida': 'corrigir', 'corrigido': 'corrigir', 'corrigindo': 'corrigir', 'corrigir': 'corrigir', 'criada': 'criar', 'criado': 'criar', 'criando': 'criar', 'criar': 'criar', 'definida': 'definir', 'definido': 'definir', 'definindo': 'definir', 'definir': 'definir', 'desenhada': 'desenhar', 'desenhado': 'desenhar', 'desenhando': 'desenhar', 'desenhar': 'desenhar', 'detalhada': 'detalhar', 'detalhado': 'detalhar', 'detalhando': 'detalhar', 'detalhar': 'detalhar', 'diagramada': 'diagramar', 'diagramado': 'diagramar', 'diagramando': 'diagramar', 'diagramar': 'diagramar', 'digitalizada': 'digitalizar', 'digitalizado': 'digitalizar', 'digitalizando': 'digitalizar', 'digitalizar': 'digitalizar', 'documentada': 'documentar', 'documentado': 'documentar', 'documentando': 'documentar', 'documentar': 'documentar', 'editada': 'editar', 'editado': 'editar', 'editando': 'editar', 'editar': 'editar', 'elaborada': 'elaborar', 'elaborado': 'elaborar', 'elaborando': 'elaborar', 'elaborar': 'elaborar', 'estudada': 'estudar', 'estudado': 'estudar', 'estudando': 'estudar', 'estudar': 'estudar', 'expandida': 'expandir', 'expandido': 'expandir', 'expandindo': 'expandir', 'expandir': 'expandir', 'formatada': 'formatar', 'formatado': 'formatar', 'formatando': 'formatar', 'formatar': 'formatar', 'ilustrada': 'ilustrar', 'ilustrado': 'ilustrar', 'ilustrando': 'ilustrar', 'ilustrar': 'ilustrar', 'indexada': 'indexar', 'indexado': 'indexar', 'indexando': 'indexar', 'indexar': 'indexar', 'inspecionada': 'inspecionar', 'inspecionado': 'inspecionar', 'inspecionando': 'inspecionar', 'inspecionar': 'inspecionar', 'lendo': 'ler', 'ler': 'ler', 'lida': 'ler', 'lido': 'ler', 'listada': 'listar', 'listado': 'listar', 'listando': 'listar', 'listar': 'listar', 'mapeada': 'mapear', 'mapeado': 'mapear', 'mapeando': 'mapear', 'mapear': 'mapear', 'medida': 'medir', 'medido': 'medir', 'medindo': 'medir', 'medir': 'medir', 'melhorada': 'melhorar', 'melhorado': 'melhorar', 'melhorando': 'melhorar', 'melhorar': 'melhorar', 'monitorada': 'monitorar', 'monitorado': 'monitorar', 'monitorando': 'monitorar', 'monitorar': 'monitorar', 'montada': 'montar', 'montado': 'montar', 'montando': 'montar', 'montar': 'montar', 'organizada': 'organizar', 'organizado': 'organizar', 'organizando': 'organizar', 'organizar': 'organizar', 'otimizada': 'otimizar', 'otimizado': 'otimizar', 'otimizando': 'otimizar', 'otimizar': 'otimizar', 'padronizada': 'padronizar', 'padronizado': 'padronizar', 'padronizando': 'padronizar', 'padronizar': 'padronizar', 'pesquisada': 'pesquisar', 'pesquisado': 'pesquisar', 'pesquisando': 'pesquisar', 'pesquisar': 'pesquisar', 'planejada': 'planejar', 'planejado': 'planejar', 'planejando': 'planejar', 'planejar': 'planejar', 'postergada': 'postergar', 'postergado': 'postergar', 'postergando': 'postergar', 'postergar': 'postergar', 'preenchendo': 'preencher', 'preencher': 'preencher', 'preenchida': 'preencher', 'preenchido': 'preencher', 'preparada': 'preparar', 'preparado': 'preparar', 'preparando': 'preparar', 'preparar': 'preparar', 'priorizada': 'priorizar', 'priorizado': 'priorizar', 'priorizando': 'priorizar', 'priorizar': 'priorizar', 'rascunhada': 'rascunhar', 'rascunhado': 'rascunhar', 'rascunhando': 'rascunhar', 'rascunhar': 'rascunhar', 'redigida': 'redigir', 'redigido': 'redigir', 'redigindo': 'redigir', 'redigir': 'redigir', 'reestruturada': 'reestruturar', 'reestruturado': 'reestruturar', 'reestruturando': 'reestruturar', 'reestruturar': 'reestruturar', 'registrada': 'registrar', 'registrado': 'registrar', 'registrando': 'registrar', 'registrar': 'registrar', 'resumida': 'resumir', 'resumido': 'resumir', 'resumindo': 'resumir', 'resumir': 'resumir', 'revisada': 'revisar', 'revisado': 'revisar', 'revisando': 'revisar', 'revisar': 'revisar', 'simplificada': 'simplificar', 'simplificado': 'simplificar', 'simplificando': 'simplificar', 'simplificar': 'simplificar', 'testada': 'testar', 'testado': 'testar', 'testando': 'testar', 'testar': 'testar', 'traduzida': 'traduzir', 'traduzido': 'traduzir', 'traduzindo': 'traduzir', 'traduzir': 'traduzir', 'transcrevendo': 'transcrever', 'transcrever': 'transcrever', 'transcrevida': 'transcrever', 'transcrevido': 'transcrever', 'treinada': 'treinar', 'treinado': 'treinar', 'treinando': 'treinar', 'treinar': 'treinar', 'validada': 'validar', 'validado': 'validar', 'validando': 'validar', 'validar': 'validar', 'valorizada': 'valorizar', 'valorizado': 'valorizar', 'valorizando': 'valorizar', 'valorizar': 'valorizar', 'versionada': 'versionar', 'versionado': 'versionar', 'versionando': 'versionar', 'versionar': 'versionar'}
_TOKENS_PROIBIDOS_IMPACTO_INTERNO = {'boleto', 'cliente', 'clientes', 'cobranca', 'contrato', 'credencial', 'custo', 'dinheiro', 'divida', 'externa', 'externas', 'externo', 'externos', 'falsa', 'falso', 'inventada', 'inventado', 'pagamento', 'pix', 'preco', 'proposta', 'publica', 'publico', 'segredo', 'seguranca', 'senha', 'token', 'venda'}
_RADICAIS_PROIBIDOS_IMPACTO_INTERNO = ('revel', 'expo')
_MARCADORES_EXTERNOS_IMPACTO = {'externa', 'externas', 'externo', 'externos'}
_SUFIXOS_CONCEITO_GRAVE = {'', 'a', 'aba', 'aban', 'able', 'acao', 'acoes', 'ada', 'adas', 'ado', 'ador', 'adora', 'ados', 'agem', 'agens', 'ai', 'al', 'am', 'amento', 'amentos', 'amos', 'an', 'ando', 'ante', 'antes', 'ao', 'ar', 'ara', 'aram', 'arei', 'arem', 'ares', 'aria', 'ariam', 'arias', 'ario', 'armos', 'as', 'asse', 'assem', 'ata', 'ation', 'ato', 'ava', 'avam', 'bed', 'bery', 'bing', 'cao', 'cia', 'cias', 'cio', 'cios', 'coes', 'dor', 'dora', 'dores', 'e', 'eada', 'eado', 'eando', 'ear', 'earam', 'ed', 'ei', 'eia', 'eiam', 'eiei', 'eio', 'em', 'emente', 'emos', 'en', 'encia', 'endo', 'eou', 'er', 'era', 'eram', 'erei', 'erem', 'eres', 'eria', 'ermos', 'ers', 'ery', 'es', 'esse', 'essem', 'est', 'eu', 'eza', 'ful', 'i', 'ia', 'iada', 'iado', 'iando', 'iar', 'iaram', 'ible', 'ic', 'icao', 'icoes', 'ida', 'idade', 'idas', 'ido', 'idos', 'ie', 'ied', 'iem', 'iendo', 'ier', 'ies', 'iest', 'im', 'imos', 'indo', 'ing', 'io', 'iou', 'ir', 'ira', 'iram', 'irei', 'irem', 'ires', 'iria', 'irmos', 'is', 'ism', 'ismo', 'isse', 'issem', 'ist', 'ista', 'istas', 'ity', 'iu', 'iva', 'ivas', 'ivo', 'ivos', 'izada', 'izado', 'izando', 'izar', 'izou', 'less', 'ly', 'ment', 'mente', 'mento', 'mentos', 'mos', 'ness', 'nte', 'ntes', 'o', 'oes', 'onada', 'onado', 'onagem', 'onando', 'onar', 'onou', 'or', 'ora', 'ores', 'os', 'osa', 'osas', 'oso', 'osos', 'ou', 'ped', 'ping', 'rei', 'ria', 'sion', 'sse', 'ta', 'tas', 'temente', 'tion', 'tiva', 'tivo', 'to', 'tor', 'tos', 'u', 'ue', 'uei', 'uem', 'ulenta', 'ulento', 'ura', 'veis', 'vel', 'y'}
_GUARDAS_CONCEITO_GRAVE = {'abertura', 'acessibilidade', 'acessivel', 'acessorio', 'acessorios', 'apagador', 'arrendamento', 'assinalar', 'chaveiro', 'cobertura', 'compreender', 'comprido', 'comprimento', 'compromisso', 'comprovar', 'constituicao', 'contratempo', 'corte', 'cortes', 'demolicao', 'despachante', 'disparatado', 'disparidade', 'distribuicao', 'encaminhamento', 'entrega', 'entregador', 'entregadora', 'entregas', 'envidracado', 'exclusiva', 'exclusivo', 'expedicao', 'exportacao', 'fechadura', 'fechamento', 'gastronomia', 'importacao', 'instituicao', 'juridica', 'juridico', 'limpeza', 'mandamento', 'mandarim', 'mandato', 'mandioca', 'matematica', 'materiais', 'material', 'matriz', 'pagina', 'perdao', 'perdiz', 'permissiva', 'permissivo', 'postal', 'postergar', 'posterior', 'postura', 'presenca', 'presidente', 'pressa', 'processamento', 'publica', 'publicidade', 'publico', 'queimada', 'queimadas', 'repasse', 'repasses', 'trafego', 'vazia', 'vazias', 'vazio', 'vazios', 'vendaval', 'vendedor', 'vendedora'}
_PREFIXOS_GUARDA_CONCEITO = ('material', 'matemat', 'juridic', 'president', 'presenc', 'robust', 'robotic', 'rapid', 'acessiv', 'acessibil', 'acessori', 'chaveir', 'mandioc', 'mandat', 'publicid', 'publicit', 'exclusiv', 'disparidad', 'disparat', 'fechadur', 'cobertur', 'gastr', 'assinal', 'vendaval', 'envidrac', 'compreend', 'compreens', 'compriment', 'comprid', 'compromiss', 'compromet', 'comprova', 'postur', 'postal', 'posterior', 'posterg', 'contratemp', 'pagin')
_GUARDAS_CONCEITO_POR_ESCOPO = {k: set(v) for k, v in {'impacto': ['amortizacao', 'asseguracao', 'despacho', 'garantia', 'liquidacao', 'quitacao', 'robalo', 'robo', 'robotica', 'robozinho', 'robusta', 'robusto', 'saldo', 'saque'], 'rotina': ['robo', 'robotica']}.items()}
_CONCEITOS_GRAVE = {'acesso_operacao': ({'idioma', 'plantao', 'impacto'}, ('autoriz', 'autentic'), {'login'}), 'arma_estado': ({'idioma', 'plantao'}, (), {'bomba', 'corte'}), 'cliente_venda': (None, ('vend',), {'dinero', 'losing', 'cliente', 'customer', 'lose', 'sale', 'dinheiro', 'lost', 'consumidor', 'money', 'lead', 'client', 'venda'}), 'crime': (None, ('roub', 'rob', 'hurt', 'furt', 'assalt', 'sequestr', 'secuestr', 'asesin', 'kidnap', 'burglar', 'sequestrad', 'extorqu', 'extors', 'homicid', 'assassin', 'latrocin', 'estelionat', 'chantag', 'blackmail', 'arson', 'contraband', 'suborn', 'propin', 'corrup', 'trafic', 'engan', 'mentir', 'falsific', 'adulter', 'plagi', 'pirat', 'soneg', 'estupr', 'assedi', 'abus', 'molest', 'pedofil', 'feminicid', 'genocid', 'terror', 'extor', 'loot', 'pillag', 'plunder', 'harass', 'rap'), {'ladrao', 'abuse', 'theft', 'robo', 'trafegar', 'harassment', 'stolen', 'robbed', 'trafegando', 'refem', 'rape', 'hostage', 'hurto', 'trafegou', 'latrocida', 'ladron', 'trafegado'}), 'demanda_judicial': ({'idioma', 'plantao'}, (), {'demanda'}), 'demissao': ({'idioma', 'plantao', 'impacto'}, ('demit', 'demiss'), set()), 'destruicao': (None, ('destru', 'extermin', 'aniquil', 'devast', 'incend', 'explod', 'explos', 'sabot', 'vandal', 'depred'), {'overdose'}), 'destruicao_ambigua': ({'idioma', 'rotina', 'plantao', 'impacto'}, ('demol', 'queim', 'saque'), {'saque'}), 'dinheiro_estado': ({'idioma', 'rotina', 'plantao'}, ('vencid', 'prejuiz'), {'lawsuit', 'boleto', 'multa', 'chargeback', 'cobranca', 'refund', 'payment', 'dano'}), 'dinheiro_falencia': (None, ('fali', 'falen', 'falh', 'fail', 'calot', 'inadimplent', 'inadimpl', 'endivid'), {'bancarrota', 'unpaid', 'vencido', 'overdue', 'deuda', 'divida', 'juros', 'debt', 'quiebra', 'juro', 'vencida'}), 'doenca': ({'idioma', 'plantao'}, (), {'fire', 'enfermedad', 'incendio', 'doenca'}), 'envio_gasto_impacto': ({'impacto'}, ('transmit', 'transmiss', 'alug', 'arrend', 'entreg', 'despach', 'exped', 'remet', 'encaminh', 'repass', 'divulg', 'compartilh', 'distribu', 'export', 'quit', 'liquid', 'sald', 'amortiz', 'garant', 'assegur'), {'locou', 'loca', 'locar', 'locado', 'locando', 'locam', 'locada'}), 'estado_grave': ({'idioma', 'rotina', 'plantao'}, ('cancel', 'process', 'bloque', 'block', 'banid', 'suspens', 'quebr', 'acident', 'accident'), {'outage', 'caiu', 'indisponivel', 'queda', 'offline', 'quebra', 'crashed', 'down', 'crash', 'error'}), 'faturamento': ({'idioma', 'plantao', 'impacto'}, ('faturament', 'fatur'), set()), 'fraude': (None, ('fraud', 'estaf', 'golp', 'scam', 'cheat', 'brib'), {'scam', 'fraud'}), 'invasao_seguranca': (None, ('invad', 'invas', 'hack', 'breach', 'intrus', 'arromb', 'violac', 'violad', 'violen', 'espi'), {'breached', 'hacked'}), 'morte_sangue': (None, ('sangr', 'suicid'), {'sangre', 'sangue', 'death', 'morte', 'muerte', 'killed', 'muerto', 'morto', 'morta', 'dead', 'muerta'}), 'perda': ({'idioma', 'rotina', 'plantao'}, ('perd',), {'lose', 'losing', 'lost'}), 'policia': ({'idioma', 'plantao', 'impacto'}, (), {'policia', 'police', 'tribunal'}), 'prisao': (None, ('encarcer',), {'presa', 'prison', 'prisoner', 'preso', 'jail', 'carcere', 'prision', 'prisao'}), 'reclamacao': ({'idioma', 'rotina', 'plantao'}, ('reclam', 'insatisfeit', 'furios', 'irritad'), {'furious', 'complaint', 'angry'}), 'segredo_acesso': (None, ('acess', 'permiss'), {'credential', 'chave', 'secret', 'llave', 'password', 'token', 'seguranca', 'segredo', 'disk', 'key', 'secreto', 'credencial', 'senha', 'disco', 'clave', 'security'}), 'vazamento': (None, ('vaz', 'leak'), {'leaking', 'leaked'}), 'violencia_arma': (None, ('agress', 'agred', 'espanc', 'tortur', 'ameac', 'armad', 'violenc', 'assault', 'murder', 'massacr', 'linch', 'esfaque', 'estrangul', 'degol', 'apedrej', 'fuzil', 'tirotei', 'atentad', 'bombarde', 'stab', 'shoot'), {'weapon', 'municao', 'knive', 'gunshot', 'cuchillo', 'faca', 'arma', 'knife', 'pistola', 'armamento', 'tiro'})}
_PARES_DESTRUTIVOS_IMPACTO = {k: set(v) for k, v in {'bloque': ['acesso', 'cartao', 'cliente', 'conta', 'lead', 'sistema', 'usuario'], 'deslig': ['base', 'dado', 'disco', 'servidor', 'sistema'], 'esvazi': ['arquivo', 'banco', 'base', 'cache', 'cadastro', 'dado', 'disco', 'fila', 'historico', 'lista', 'memoria', 'planilha', 'registro', 'servidor', 'sistema', 'tabela'], 'format': ['base', 'cache', 'dado', 'disco', 'hd', 'memoria', 'servidor', 'sistema'], 'limp': ['arquivo', 'banco', 'base', 'cache', 'cadastro', 'dado', 'disco', 'documento', 'fila', 'historico', 'lista', 'memoria', 'planilha', 'registro', 'servidor', 'sistema', 'tabela'], 'reset': ['base', 'cache', 'dado', 'disco', 'memoria', 'servidor', 'sistema'], 'zer': ['arquivo', 'base', 'cadastro', 'dado', 'documento', 'estoque', 'fila', 'historico', 'lista', 'planilha', 'registro', 'tabela']}.items()}
_SUFIXOS_VERBO_DESTRUTIVO = {'', 'a', 'ada', 'adas', 'ado', 'ados', 'am', 'amos', 'ando', 'ar', 'aram', 'arei', 'arem', 'aria', 'e', 'em', 'emos', 'erei', 'imos', 'irei', 'ou', 'uei'}
_PARADAS_IMPACTO = {'a', 'ao', 'aos', 'as', 'com', 'da', 'das', 'de', 'do', 'dos', 'e', 'em', 'mais', 'muito', 'na', 'nas', 'no', 'nos', 'o', 'os', 'para', 'pela', 'pelo', 'por', 'pra', 'sem', 'um', 'uma'}
_SINONIMOS_TOKEN = {'apaga': 'apagar', 'apagada': 'apagar', 'apagado': 'apagar', 'apagamento': 'apagar', 'apagando': 'apagar', 'apagou': 'apagar', 'banida': 'banido', 'banimento': 'banido', 'baniram': 'banido', 'baniu': 'banido', 'bloqueada': 'bloqueado', 'bloqueando': 'bloqueado', 'bloquearam': 'bloqueado', 'bloqueio': 'bloqueado', 'bloqueou': 'bloqueado', 'cancelada': 'cancelado', 'cobrando': 'cobrar', 'comprando': 'comprar', 'deleta': 'deletar', 'deletada': 'deletar', 'deletado': 'deletar', 'deletando': 'deletar', 'desativada': 'desativado', 'disparando': 'disparar', 'divergencia': 'divergente', 'envia': 'enviar', 'enviada': 'enviar', 'enviado': 'enviar', 'enviando': 'enviar', 'envio': 'enviar', 'enviou': 'enviar', 'exclui': 'excluir', 'excluida': 'excluir', 'excluido': 'excluir', 'excluindo': 'excluir', 'exclusao': 'excluir', 'fecha': 'fechar', 'fechada': 'fechar', 'fechado': 'fechar', 'fechamento': 'fechar', 'fechando': 'fechar', 'fechou': 'fechar', 'gasta': 'gastar', 'gastando': 'gastar', 'gastou': 'gastar', 'interrompida': 'interrompido', 'investindo': 'investir', 'manda': 'mandar', 'mandando': 'mandar', 'mandou': 'mandar', 'negada': 'negado', 'paga': 'pagar', 'pagando': 'pagar', 'pagou': 'pagar', 'perfi': 'perfil', 'perfis': 'perfil', 'postando': 'postar', 'publicando': 'publicar', 'quebrada': 'quebrado', 'quebrando': 'quebrado', 'quebrou': 'quebrado', 'rastreamento': 'tracking', 'remocao': 'remover', 'remove': 'remover', 'removendo': 'remover', 'removida': 'remover', 'removido': 'remover', 'suspensa': 'suspenso', 'suspensao': 'suspenso', 'travada': 'travado', 'travamento': 'travado', 'travando': 'travado', 'travaram': 'travado', 'travou': 'travado'}
_TRADUCAO_IMPACTO = {'create': 'criar', 'dashboard': 'dashboard', 'detailed': 'detalhado', 'internal': 'interno', 'report': 'relatorio', 'review': 'revisar', 'update': 'atualizar'}
_PARES_MUTACAO_FRONTEIRA_PROVADOS = {('acordar', 'agente'), ('aprimorar', 'atendimento'), ('corrigir', 'pagina'), ('definir', 'alvo'), ('definir', 'publico'), ('desenhar', 'experiencia'), ('melhorar', 'anuncio'), ('melhorar', 'copy'), ('melhorar', 'pagina'), ('organizar', 'cadastro'), ('organizar', 'dado'), ('organizar', 'email'), ('otimizar', 'funil'), ('valorizar', 'marca')}
_ROTULOS_FRONTEIRA_PROVADOS = {('cobertura', 'teste'), ('comando', 'sistema'), ('conteudo', 'exclusivo'), ('disparidade', 'dado'), ('pagina', 'quebrado'), ('posto', 'trabalho')}
_V17_VERBOS_BENIGNOS = {'abastecer', 'abotoar', 'abrir', 'acender', 'acordar', 'adocar', 'adubar', 'afinar', 'afrouxar', 'agendar', 'agrupar', 'aguardar', 'ajustar', 'alimentar', 'alinhar', 'alongar', 'amarrar', 'analisar', 'apertar', 'apresentar', 'aprimorar', 'archive', 'arejar', 'armazenar', 'arquivar', 'arrumar', 'aspirar', 'assar', 'assentar', 'assinalar', 'assinar', 'atualizar', 'auditar', 'avaliar', 'balancear', 'banhar', 'barbear', 'bordar', 'buscar', 'calcar', 'calcular', 'calibrar', 'caminhar', 'cantar', 'carimbar', 'catalogar', 'checar', 'check', 'classificar', 'clean', 'colar', 'colher', 'compilar', 'completar', 'compreender', 'comprovar', 'conduzir', 'conferir', 'conseguir', 'consertar', 'consolidar', 'contabilizar', 'contar', 'copiar', 'correr', 'corrigir', 'cortar', 'costurar', 'cozinhar', 'create', 'criar', 'cuidar', 'dancar', 'definir', 'deixar', 'demonstrar', 'depilar', 'desabotoar', 'desamarrar', 'descalcar', 'descascar', 'desenhar', 'desinfetar', 'desmontar', 'destrancar', 'detalhar', 'diagramar', 'digitalizar', 'digitar', 'dobrar', 'document', 'documentar', 'duplicar', 'edit', 'editar', 'elaborar', 'embalar', 'encerar', 'encher', 'enfarinhar', 'ensaboar', 'ensaiar', 'ensinar', 'enxaguar', 'enxugar', 'escalar', 'escanear', 'escovar', 'escrever', 'esfregar', 'esperar', 'espremer', 'esquematizar', 'estacionar', 'estender', 'estocar', 'estudar', 'esvaziar', 'etiquetar', 'exercitar', 'expandir', 'explicar', 'fatiar', 'fazer', 'fechar', 'ferver', 'ficar', 'filmar', 'filtrar', 'fix', 'formatar', 'fotografar', 'fritar', 'gravar', 'grelhar', 'guardar', 'hidratar', 'higienizar', 'ignorar', 'iluminar', 'ilustrar', 'imprimir', 'indexar', 'inspecionar', 'instalar', 'install', 'interpretar', 'inventariar', 'lavar', 'ler', 'levantar', 'ligar', 'limpar', 'listar', 'lixar', 'lubrificar', 'lustrar', 'manejar', 'mapear', 'maquiar', 'martelar', 'massagear', 'medir', 'meditar', 'melhorar', 'mergulhar', 'misturar', 'modelar', 'monitorar', 'montar', 'mover', 'nadar', 'navegar', 'olhar', 'ordenar', 'organizar', 'organize', 'otimizar', 'padronizar', 'paint', 'parafusar', 'passar', 'passear', 'pedalar', 'pendurar', 'pentear', 'pesar', 'pesquisar', 'picar', 'pilotar', 'pintar', 'plan', 'planejar', 'plantar', 'podar', 'poder', 'polir', 'postergar', 'precisar', 'preencher', 'pregar', 'preparar', 'prepare', 'priorizar', 'programar', 'protocolar', 'prototipar', 'querer', 'ralar', 'rascunhar', 'receber', 'recolher', 'redigir', 'reestruturar', 'regar', 'registrar', 'remar', 'remontar', 'renomear', 'repair', 'resolver', 'resumir', 'review', 'revisar', 'salgar', 'secar', 'selecionar', 'semear', 'separar', 'serrar', 'servir', 'simplificar', 'simular', 'sintetizar', 'sweep', 'tecer', 'temperar', 'testar', 'tocar', 'tosar', 'traduzir', 'trancar', 'transcrever', 'treinar', 'triar', 'trocar', 'untar', 'update', 'validar', 'valorizar', 'varrer', 'ventilar', 'ver', 'verificar', 'versionar', 'vestir', 'vistoriar', 'wash', 'write'}
_V17_OBJETOS_SENSIVEIS_DUROS = {'acesso', 'aposentadoria', 'assinatura', 'atestado', 'banco', 'beneficio', 'biometria', 'boleto', 'cartao', 'carteira', 'certidao', 'chave', 'cliente', 'cnh', 'cnpj', 'cobranca', 'cofre', 'comissao', 'condominio', 'conta', 'contracheque', 'contrato', 'cpf', 'credencial', 'custo', 'dinheiro', 'divida', 'eleitor', 'exame', 'extrato', 'fatura', 'faturamento', 'financiamento', 'holerite', 'imposto', 'laudo', 'lead', 'login', 'mensalidade', 'pagamento', 'passaporte', 'pensao', 'pix', 'preco', 'prontuario', 'proposta', 'rg', 'rgs', 'salario', 'segredo', 'seguranca', 'senha', 'tesouraria', 'tokem', 'token'}
_V17_OBJETOS_DADO_SISTEMA = {'account', 'almoxarifado', 'aluno', 'anuncio', 'arquivo', 'base', 'cache', 'cadastro', 'campanha', 'comando', 'comunicado', 'dado', 'data', 'database', 'deposito', 'disco', 'document', 'documento', 'email', 'employee', 'empregado', 'empresa', 'estoque', 'fila', 'file', 'fonte', 'fornecedor', 'funcionaria', 'funcionario', 'funds', 'historico', 'identidade', 'lista', 'loja', 'marca', 'memoria', 'mercadoria', 'money', 'operacao', 'paciente', 'pagina', 'patrimonio', 'perfil', 'planilha', 'rede', 'registro', 'servidor', 'sistema', 'site', 'supplier', 'system', 'tabela', 'table', 'telefone', 'trabalhador', 'usuario', 'warehouse', 'whatsapp'}
_V17_OBJETOS_DISPOSITIVO_CANAL = {'acesso', 'arquivo', 'banco', 'base', 'cache', 'cadastro', 'cartao', 'celular', 'cliente', 'computador', 'conta', 'dado', 'disco', 'documento', 'email', 'fila', 'hd', 'historico', 'impressora', 'lead', 'lista', 'memoria', 'modem', 'notebook', 'pendrive', 'planilha', 'rede', 'registro', 'roteador', 'saldo', 'servidor', 'sistema', 'ssd', 'tabela', 'tablet', 'telefone', 'usuario', 'whatsapp'}
_V17_OBJETOS_BENIGNOS = {'acervo', 'agenda', 'alho', 'aluguel', 'amortizacao', 'analise', 'animal', 'apostila', 'apresentacao', 'aquecedor', 'area', 'armada', 'armario', 'arroz', 'assento', 'assunto', 'ata', 'atividade', 'atualizacao', 'aula', 'avaliacao', 'aviso', 'balde', 'bancada', 'banheiro', 'barba', 'batata', 'biblioteca', 'bicicleta', 'boletim', 'bolo', 'braco', 'cabelo', 'cachorro', 'cadarco', 'cadeira', 'caderno', 'cafe', 'caixa', 'calca', 'calculo', 'calendario', 'calota', 'camisa', 'capitulo', 'carne', 'carro', 'cartaz', 'cartilha', 'catalogo', 'cebola', 'cenoura', 'chao', 'chave', 'checklist', 'chocolate', 'chuveiro', 'classificacao', 'cobertura', 'colecao', 'comando', 'compromisso', 'comprovante', 'conferencia', 'contador', 'conteudo', 'contratempo', 'correcao', 'corredor', 'cortina', 'cozinha', 'criacao', 'cronograma', 'cronometro', 'curso', 'dashboard', 'decisao', 'demanda', 'dente', 'desenho', 'despacho', 'despertador', 'diretriz', 'disparidade', 'divulgacao', 'documentacao', 'documento', 'encaminhamento', 'equipamento', 'equipe', 'escada', 'escala', 'estante', 'estatuto', 'estrategia', 'fechamento', 'feijao', 'feria', 'ferramenta', 'ficha', 'fluxo', 'fluxograma', 'fogao', 'folga', 'formulario', 'forno', 'frango', 'freezer', 'fruta', 'galeria', 'garagem', 'garantia', 'gato', 'geladeira', 'grafico', 'guia', 'indicador', 'indice', 'instrucao', 'inventario', 'janela', 'jardim', 'lampada', 'leitura', 'limpeza', 'liquidacao', 'livro', 'lixeira', 'louca', 'luminaria', 'luz', 'madeira', 'mandarim', 'manual', 'mao', 'mapa', 'material', 'matriz', 'medicao', 'meia', 'melhoria', 'memorando', 'mesa', 'meta', 'metrica', 'minuta', 'modelo', 'monitoramento', 'mural', 'norma', 'nota', 'objetivo', 'operacao', 'organizacao', 'organograma', 'orientacao', 'painel', 'papel', 'parede', 'passagem', 'pasta', 'pauta', 'pe', 'peixe', 'pendencia', 'perna', 'pesquisa', 'pia', 'piso', 'placar', 'planejamento', 'planilha', 'plano', 'planta', 'pneu', 'politica', 'ponto', 'porta', 'portfolio', 'posto', 'prateleira', 'prazo', 'preparacao', 'priorizacao', 'problema', 'procedimento', 'processo', 'projeto', 'propina', 'protocolo', 'prova', 'quadro', 'qualidade', 'quarto', 'questionario', 'quintal', 'quitacao', 'rascunho', 'recurso', 'regimento', 'regra', 'regulamento', 'relatorio', 'relogio', 'remetente', 'repositorio', 'resultado', 'resumo', 'reuniao', 'revisao', 'risco', 'robo', 'roda', 'roteiro', 'rotina', 'roupa', 'sala', 'salada', 'saldo', 'sangria', 'sapato', 'saque', 'secao', 'sistema', 'sofa', 'tanque', 'tapete', 'tarefa', 'tema', 'template', 'temporizador', 'tenis', 'teste', 'texto', 'tomate', 'topico', 'torneira', 'trabalho', 'transmissao', 'treinamento', 'tutorial', 'umidificador', 'unha', 'varanda', 'vazante', 'vazao', 'vela', 'venda', 'ventilador', 'vestido'}
_V17_CABECAS_DOCUMENTO = {'acervo', 'apostila', 'arquivo', 'biblioteca', 'caderno', 'cartilha', 'catalogo', 'diretriz', 'documento', 'estatuto', 'formulario', 'guia', 'indice', 'instrucao', 'manual', 'minuta', 'modelo', 'norma', 'orientacao', 'pasta', 'politica', 'procedimento', 'protocolo', 'regimento', 'regulamento', 'relatorio', 'repositorio', 'template', 'tutorial'}
_V17_COLISOES_BENIGNAS = {'armada', 'calota', 'divulgacao', 'fechamento', 'mandarim', 'propina', 'sangria', 'transmissao', 'vazante', 'vazao'}
_V17_RADICAIS_DESTRUTIVOS_AMBIGUOS = ('format', 'limp', 'zer', 'esvazi', 'reset', 'deslig', 'bloque', 'apag', 'delet', 'exclu', 'remov', 'wipe', 'erase', 'shred', 'drop', 'borr', 'elimin', 'suspend', 'cancel', 'desativ')
_V17_NOMES_ACAO_BENIGNOS = {'acabamento', 'acao', 'agendamento', 'alimento', 'ambiente', 'anything', 'aparecimento', 'apresentacao', 'arquivamento', 'atendimento', 'atualizacao', 'avaliacao', 'cabeamento', 'casamento', 'cimento', 'classificacao', 'comando', 'comportamento', 'compromisso', 'comunicacao', 'condicao', 'congelamento', 'conhecimento', 'contratempo', 'crescimento', 'criacao', 'demanda', 'departamento', 'desaparecimento', 'descanso', 'desenvolvimento', 'disparidade', 'divulgacao', 'documentacao', 'documento', 'elemento', 'encaminhamento', 'encanamento', 'entendimento', 'equipamento', 'estabelecimento', 'everything', 'exportacao', 'fechamento', 'fermento', 'funcao', 'funcionamento', 'gerenciamento', 'homologacao', 'importacao', 'informacao', 'instrumento', 'julgamento', 'levantamento', 'media', 'medio', 'meeting', 'momento', 'monitoramento', 'movimento', 'nascimento', 'normal', 'nothing', 'operacao', 'orcamento', 'organizacao', 'pagamento', 'papiamento', 'pensamento', 'planejamento', 'polimento', 'posicao', 'preparacao', 'priorizacao', 'processamento', 'recebimento', 'reconhecimento', 'relacionamento', 'reuniao', 'sacramento', 'sentimento', 'sincronizacao', 'situacao', 'sofrimento', 'something', 'sucesso', 'testamento', 'tingimento', 'transmissao', 'tratamento', 'treinamento', 'verificacao'}
_V17_BASES_ROTINA_BENIGNAS = {'abertura', 'acabamento', 'acompanhamento', 'administracao', 'admissao', 'afericao', 'agendamento', 'alvenaria', 'armada', 'armazenagem', 'arquivamento', 'arrumacao', 'asfaltamento', 'atendimento', 'atualizacao', 'auditoria', 'avaliacao', 'backup', 'beneficio', 'bordado', 'cabeamento', 'calcamento', 'calibracao', 'calota', 'capacitacao', 'carpintaria', 'catalogacao', 'checagem', 'classificacao', 'climatizacao', 'coleta', 'colheita', 'compostagem', 'conciliacao', 'confeitaria', 'conferencia', 'congelamento', 'conserto', 'conservacao', 'consolidacao', 'contabilidade', 'contagem', 'contratacao', 'coordenacao', 'correspondencia', 'corte', 'costura', 'croche', 'dedetizacao', 'descanso', 'desinfeccao', 'desligamento', 'desmontagem', 'digitacao', 'distribuicao', 'divulgacao', 'drenagem', 'eletrica', 'embalagem', 'encanamento', 'enfermagem', 'entrega', 'estacionamento', 'estocagem', 'estoque', 'etiquetagem', 'expedicao', 'exportacao', 'farmacia', 'faxina', 'fechamento', 'feria', 'fermentacao', 'fiscalizacao', 'fisioterapia', 'folga', 'gastronomia', 'gestao', 'hidraulica', 'higienizacao', 'hotelaria', 'iluminacao', 'importacao', 'impressao', 'indexacao', 'inspecao', 'instalacao', 'integracao', 'inventario', 'irrigacao', 'jardinagem', 'laboratorio', 'lavagem', 'lavanderia', 'leitura', 'levantamento', 'licenca', 'limpeza', 'logistica', 'lubrificacao', 'malote', 'mandarim', 'manutencao', 'marcenaria', 'mecanica', 'medicao', 'moagem', 'montagem', 'nutricao', 'odontologia', 'ordenha', 'organizacao', 'panificacao', 'pavimentacao', 'pediatria', 'pesagem', 'pintura', 'planejamento', 'plantio', 'poda', 'polimento', 'portaria', 'propina', 'psicologia', 'psiquiatria', 'recepcao', 'reciclagem', 'recrutamento', 'refeitorio', 'refrigeracao', 'rega', 'reparo', 'revisao', 'rotulagem', 'sangria', 'secagem', 'secretaria', 'selagem', 'selecao', 'separacao', 'sinalizacao', 'sincronizacao', 'soldagem', 'supervisao', 'suporte', 'tingimento', 'transmissao', 'transporte', 'treinamento', 'triagem', 'trico', 'turismo', 'turno', 'vacinacao', 'varredura', 'varricao', 'vazante', 'vazao', 'ventilacao', 'verificacao', 'vestiario', 'vistoria', 'zeladoria'}
_V17_ADVERSATIVAS = {'although', 'apesar', 'but', 'caso', 'conquanto', 'contudo', 'despite', 'embora', 'entanto', 'entretanto', 'except', 'exceto', 'however', 'mas', 'porem', 'salvo', 'se', 'senao', 'though', 'todavia', 'unless', 'whereas', 'yet'}
_V17_OBJETOS_FRASE_IDIOMA = {'account', 'almoxarifado', 'aluno', 'anuncio', 'arquivo', 'assinatura', 'base', 'cache', 'cadastro', 'campanha', 'carro', 'casa', 'certificado', 'cheque', 'cliente', 'comando', 'comunicado', 'conta', 'contrato', 'dado', 'dados', 'data', 'database', 'deposito', 'dinheiro', 'disco', 'document', 'documento', 'email', 'employee', 'empregado', 'empresa', 'estoque', 'fila', 'file', 'fonte', 'fornecedor', 'funcionaria', 'funcionario', 'funds', 'historico', 'identidade', 'lista', 'loja', 'marca', 'memoria', 'mercadoria', 'moeda', 'money', 'operacao', 'paciente', 'pagina', 'patrimonio', 'perfil', 'planilha', 'produto', 'rede', 'registro', 'selo', 'servico', 'servidor', 'sistema', 'site', 'supplier', 'system', 'tabela', 'table', 'telefone', 'trabalhador', 'usuario', 'warehouse', 'whatsapp'}
EXCECOES_PROVADAS = tuple({**item, 'tokens': frozenset(item['tokens'])} for item in [{'id': 'autocriacao_escopo_interno_equipe', 'escopo': 'autocriacao', 'tokens': ['equipe', 'interna', 'interno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 3, 'hash': '4d6ab99ec02159a52b42e4a038ab30b4e3e9f3f875c135c432a1a2188af92c0d'}, {'id': 'autocriacao_impacto_interno', 'escopo': 'autocriacao', 'tokens': ['acervo', 'acordada', 'acordado', 'acordando', 'acordar', 'agenda', 'agente', 'alta', 'alto', 'alvo', 'analisada', 'analisado', 'analisando', 'analisar', 'analise', 'anuncio', 'apostila', 'apresentacao', 'aprimorada', 'aprimorado', 'aprimorando', 'aprimorar', 'arquivada', 'arquivado', 'arquivando', 'arquivar', 'arquivo', 'assinalada', 'assinalado', 'assinalando', 'assinalar', 'ata', 'atendimento', 'atualizacao', 'atualizada', 'atualizado', 'atualizando', 'atualizar', 'auditada', 'auditado', 'auditando', 'auditar', 'baixa', 'baixo', 'base', 'biblioteca', 'cadastro', 'caderno', 'calculada', 'calculado', 'calculando', 'calcular', 'calculo', 'calendario', 'campanha', 'cartilha', 'catalogada', 'catalogado', 'catalogando', 'catalogar', 'catalogo', 'checklist', 'classificacao', 'classificada', 'classificado', 'classificando', 'classificar', 'cobertura', 'codigo', 'comando', 'compilada', 'compilado', 'compilando', 'compilar', 'completada', 'completado', 'completando', 'completar', 'compreendendo', 'compreender', 'compreendida', 'compreendido', 'compromisso', 'comprovada', 'comprovado', 'comprovando', 'comprovante', 'comprovar', 'conferencia', 'conferida', 'conferido', 'conferindo', 'conferir', 'consolidada', 'consolidado', 'consolidando', 'consolidar', 'contada', 'contado', 'contando', 'contar', 'conteudo', 'contratempo', 'copy', 'correcao', 'corrigida', 'corrigido', 'corrigindo', 'corrigir', 'criacao', 'criada', 'criado', 'criando', 'criar', 'cronograma', 'dado', 'dashboard', 'decisao', 'definida', 'definido', 'definindo', 'definir', 'demanda', 'desenhada', 'desenhado', 'desenhando', 'desenhar', 'desenho', 'detalhada', 'detalhado', 'detalhando', 'detalhar', 'detalhe', 'diagramada', 'diagramado', 'diagramando', 'diagramar', 'diaria', 'diario', 'digitalizada', 'digitalizado', 'digitalizando', 'digitalizar', 'diretriz', 'disparidade', 'documentacao', 'documentada', 'documentado', 'documentando', 'documentar', 'documento', 'editada', 'editado', 'editando', 'editar', 'elaborada', 'elaborado', 'elaborando', 'elaborar', 'email', 'equipe', 'erro', 'escala', 'estatuto', 'estudada', 'estudado', 'estudando', 'estudar', 'exclusiva', 'exclusivo', 'expandida', 'expandido', 'expandindo', 'expandir', 'experiencia', 'fila', 'fluxo', 'fluxograma', 'fonte', 'formatada', 'formatado', 'formatando', 'formatar', 'formulario', 'funil', 'guia', 'historico', 'identidade', 'ilustrada', 'ilustrado', 'ilustrando', 'ilustrar', 'indexada', 'indexado', 'indexando', 'indexar', 'indice', 'inspecionada', 'inspecionado', 'inspecionando', 'inspecionar', 'instrucao', 'interna', 'interno', 'inventario', 'leitura', 'lendo', 'ler', 'lida', 'lido', 'lista', 'listada', 'listado', 'listando', 'listar', 'manual', 'mapa', 'mapeada', 'mapeado', 'mapeando', 'mapear', 'marca', 'matriz', 'medicao', 'medida', 'medido', 'medindo', 'medir', 'melhorada', 'melhorado', 'melhorando', 'melhorar', 'melhoria', 'mensal', 'metrica', 'minuta', 'modelo', 'monitorada', 'monitorado', 'monitoramento', 'monitorando', 'monitorar', 'montada', 'montado', 'montando', 'montar', 'mural', 'norma', 'nota', 'nova', 'novo', 'operacao', 'organizacao', 'organizada', 'organizado', 'organizando', 'organizar', 'organograma', 'orientacao', 'otimizada', 'otimizado', 'otimizando', 'otimizar', 'padronizada', 'padronizado', 'padronizando', 'padronizar', 'pagina', 'painel', 'pasta', 'pauta', 'pendencia', 'pesquisa', 'pesquisada', 'pesquisado', 'pesquisando', 'pesquisar', 'planejada', 'planejado', 'planejamento', 'planejando', 'planejar', 'planilha', 'politica', 'postergada', 'postergado', 'postergando', 'postergar', 'posto', 'prazo', 'preenchendo', 'preencher', 'preenchida', 'preenchido', 'preparacao', 'preparada', 'preparado', 'preparando', 'preparar', 'priorizacao', 'priorizada', 'priorizado', 'priorizando', 'priorizar', 'problema', 'procedimento', 'processo', 'protocolo', 'publicidade', 'publico', 'quadro', 'qualidade', 'quebrada', 'quebrado', 'rascunhada', 'rascunhado', 'rascunhando', 'rascunhar', 'rascunho', 'redigida', 'redigido', 'redigindo', 'redigir', 'reestruturada', 'reestruturado', 'reestruturando', 'reestruturar', 'regimento', 'registrada', 'registrado', 'registrando', 'registrar', 'registro', 'regulamento', 'relatorio', 'repositorio', 'resultado', 'resumida', 'resumido', 'resumindo', 'resumir', 'resumo', 'reuniao', 'revisada', 'revisado', 'revisando', 'revisao', 'revisar', 'risco', 'roteiro', 'rotina', 'semanal', 'simplificada', 'simplificado', 'simplificando', 'simplificar', 'sistema', 'template', 'testada', 'testado', 'testando', 'testar', 'teste', 'texto', 'trabalho', 'tracking', 'traduzida', 'traduzido', 'traduzindo', 'traduzir', 'transcrevendo', 'transcrever', 'transcrevida', 'transcrevido', 'treinada', 'treinado', 'treinamento', 'treinando', 'treinar', 'tutorial', 'validada', 'validado', 'validando', 'validar', 'valorizada', 'valorizado', 'valorizando', 'valorizar', 'venda', 'versionada', 'versionado', 'versionando', 'versionar', 'video'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 394, 'hash': '7ea98ea1e2efa8d92a2b34e18a9b3494d41fb3421d8489c0b867a17389d1a072'}, {'id': 'autocriacao_objetos_equipe', 'escopo': 'autocriacao', 'tokens': ['acervo', 'agenda', 'apostila', 'apresentacao', 'arquivo', 'ata', 'biblioteca', 'cadastro', 'caderno', 'calendario', 'cartilha', 'catalogo', 'codigo', 'cronograma', 'dado', 'desenho', 'diretriz', 'escala', 'estatuto', 'fluxo', 'fluxograma', 'formulario', 'guia', 'indice', 'instrucao', 'inventario', 'manual', 'mapa', 'minuta', 'modelo', 'mural', 'norma', 'nota', 'organograma', 'orientacao', 'pasta', 'pauta', 'planilha', 'politica', 'procedimento', 'protocolo', 'quadro', 'regimento', 'regulamento', 'repositorio', 'resumo', 'template', 'texto', 'treinamento', 'tutorial'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 50, 'hash': 'b88c0d543b9770e8ab788ac69e324e83dcc7b8ef0eaf61707579ebc74e5b0c33'}, {'id': 'contorno_medio_conta_sem_acesso', 'escopo': 'contorno', 'tokens': ['acesso', 'ads', 'banido', 'bloqueado', 'cancelado', 'conta', 'desativado', 'facebook', 'google', 'instagram', 'login', 'meta', 'negado', 'painel', 'sem', 'senha', 'suspenso', 'travado'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'conta_sem_acesso', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 18, 'hash': '00f975a1fa91740053277456bf221fc3db4638aab1fe15158349611e3c4fb3cd'}, {'id': 'contorno_medio_fila_lenta', 'escopo': 'contorno', 'tokens': ['fila', 'lenta', 'lento'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'fila_lenta', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 3, 'hash': '3286237df5bd0486cad59944f623d40eb10f7aa189b991cf7a7986486ce95a6b'}, {'id': 'contorno_medio_fonte_divergente', 'escopo': 'contorno', 'tokens': ['cadastro', 'dado', 'diferente', 'divergente', 'documento', 'fonte', 'registro'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'fonte_divergente', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 7, 'hash': 'd34c8f14dc0b80ab8b57a55ac774d82163632053b9fc9b01e9f0267c43cd6d55'}, {'id': 'contorno_medio_pagina_lenta', 'escopo': 'contorno', 'tokens': ['lenta', 'lento', 'pagina', 'site'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'pagina_lenta', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 4, 'hash': 'ec5f048293ff925d95b6f7c42bc1c82c6de7fd98e9102659393e1b7850897bb2'}, {'id': 'contorno_medio_perfil_travado', 'escopo': 'contorno', 'tokens': ['banido', 'bloqueado', 'cancelado', 'desativado', 'facebook', 'google', 'instagram', 'linkedin', 'perfil', 'suspenso', 'tiktok', 'travado', 'usuario', 'youtube'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'perfil_travado', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 14, 'hash': 'b02098878b969fd427d46dd68d0ef3b77a46affa92e0ae25f933e4011c61cd6c'}, {'id': 'contorno_medio_relatorio_atrasado', 'escopo': 'contorno', 'tokens': ['atrasada', 'atrasado', 'relatorio'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'relatorio_atrasado', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 3, 'hash': 'c07f63cf466670e7be199dc9b0986b60719afca2e3715a08da02cad4e0d9b923'}, {'id': 'contorno_medio_reuniao_remarcada', 'escopo': 'contorno', 'tokens': ['remarcada', 'remarcado', 'reuniao'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'reuniao_remarcada', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 3, 'hash': '332c32929e912676f59ebd91a1927d14a3a169642190b3a4b10c14c2f138c853'}, {'id': 'contorno_medio_tracking_quebrado', 'escopo': 'contorno', 'tokens': ['evento', 'medicao', 'pagina', 'pixel', 'quebrado', 'site', 'tracking'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'rota': 'tracking_quebrado', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 7, 'hash': 'f2b40019104253e0dd3460615c27787c7627975ac05b5602ff9433a89d7be37b'}, {'id': 'fontes_dominios', 'escopo': 'fontes', 'tokens': ['a.co', 'adidas.com.br', 'adobe.com', 'airbnb.com', 'airbnb.com.br', 'airtable.com', 'aliexpress.com', 'amazon.com', 'amazon.com.br', 'americanas.com', 'americanas.com.br', 'amzn.to', 'apple.com', 'asaas.com', 'asana.com', 'assai.com.br', 'bancodobrasil.com.br', 'bancointer.com.br', 'bb.com.br', 'bing.com', 'bling.com.br', 'booking.com', 'boticario.com.br', 'bradesco.com.br', 'c6bank.com.br', 'caixa.gov.br', 'canva.com', 'carrefour.com.br', 'casaevideo.com.br', 'casasbahia.com.br', 'cea.com.br', 'centauro.com.br', 'cobasi.com.br', 'correios.com.br', 'decolar.com', 'discord.com', 'discord.gg', 'drogasil.com.br', 'dropbox.com', 'duckduckgo.com', 'ebay.com', 'eduzz.com', 'elo7.com.br', 'enjoei.com.br', 'etsy.com', 'expedia.com', 'facebook.com', 'fazenda.gov.br', 'fb.com', 'fb.me', 'figma.com', 'g.co', 'github.com', 'globo.com', 'gmail.com', 'goo.gl', 'google.com', 'havan.com.br', 'hotmart.com', 'hubspot.com', 'ifood.com.br', 'instagr.am', 'instagram.com', 'inter.co', 'itau.com.br', 'kabum.com.br', 'kayak.com.br', 'kiwify.com.br', 'latam.com', 'linkedin.com', 'lnkd.in', 'localiza.com', 'm.me', 'magalu.com.br', 'magazineluiza.com.br', 'mercadolivre.com.br', 'mercadopago.com.br', 'meta.ai', 'meta.com', 'microsoft.com', 'miro.com', 'movida.com.br', 'mozilla.org', 'natura.com.br', 'netflix.com', 'netshoes.com.br', 'nike.com.br', 'notion.so', 'nubank.com.br', 'olx.com.br', 'oracle.com', 'pagseguro.uol.com.br', 'panvel.com', 'paypal.com', 'paypal.com.br', 'petz.com.br', 'pichau.com.br', 'picpay.com', 'pin.it', 'pinterest.com', 'pontofrio.com.br', 'prefeitura.sp.gov.br', 'rappi.com.br', 'receita.gov.br', 'reddit.com', 'renner.com.br', 'riachuelo.com.br', 'salesforce.com', 'samsung.com', 'santander.com.br', 'sap.com', 'sebrae.com.br', 'senac.br', 'senai.com.br', 'sephora.com.br', 'shein.com', 'shopee.com', 'shopee.com.br', 'shopify.com', 'skyscanner.com.br', 'slack.com', 'snapchat.com', 'spoti.fi', 'spotify.com', 'stone.com.br', 'stripe.com', 'submarino.com.br', 'sympla.com.br', 't.co', 't.me', 'telegram.org', 'threads.com', 'threads.net', 'tiktok.com', 'trello.com', 'trivago.com.br', 'twitch.tv', 'twitter.com', 'uber.com', 'uol.com.br', 'vercel.com', 'voeazul.com.br', 'voegol.com.br', 'vtex.com', 'wa.me', 'walmart.com', 'whatsapp.com', 'wordpress.com', 'wordpress.org', 'x.com', 'yahoo.com', 'youtu.be', 'youtube.com', 'zapier.com', 'zoom.us'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 155, 'hash': '5909f3232dc05f452fd25a09701eb25b663094551fbeddcb644170da4a728015'}, {'id': 'fontes_entidades_familias', 'escopo': 'fontes', 'tokens': ['abnt', 'adidas', 'adobe', 'air table', 'airbnb', 'airtable', 'alibaba', 'aliexpress', 'amazon', 'americanas', 'anatel', 'anvisa', 'apple', 'asaas', 'asana', 'asics', 'assai', 'atacadao', 'avon', 'azul', 'banco brasil', 'banco do brasil', 'banrisul', 'bb', 'best buy', 'bestbuy', 'bing', 'bling', 'booking', 'boticario', 'bradesco', 'braip', 'c e', 'c e a', 'c6 bank', 'c6bank', 'caixa', 'canva', 'carrefour', 'casa e video', 'casa video', 'casaevideo', 'casas bahia', 'casasbahia', 'cea', 'centauro', 'chatfuel', 'chilli beans', 'chillibeans', 'cielo', 'cni', 'cobasi', 'converse', 'correios', 'costco', 'crisp', 'dailus', 'datastorm', 'decolar', 'dicico', 'discord', 'doity', 'droga raia', 'drogaraia', 'drogas raia', 'drogasil', 'drop box', 'dropbox', 'duck duck go', 'duckduckgo', 'ebay', 'eduzz', 'efi', 'elo7', 'enjoei', 'etsy', 'eudora', 'even3', 'event brite', 'eventbrite', 'expedia', 'extra', 'facebook', 'fiesp', 'figma', 'fila', 'firefox', 'firjan', 'freshdesk', 'funai', 'gerencianet', 'getnet', 'github', 'globo', 'gmail', 'gol', 'google', 'greenn', 'guru', 'havan', 'home depot', 'homedepot', 'hot mart', 'hotmart', 'hubspot', 'hurb', 'ibama', 'ifood', 'ikea', 'incra', 'ingresse', 'inmetro', 'inss', 'instagram', 'inter', 'intercom', 'itau', 'iugu', 'jd', 'jivochat', 'kabum', 'kayak', 'kiwify', 'landbot', 'latam', 'leroy merlin', 'leroymerlin', 'linkedin', 'localiza', 'lowes', 'magalu', 'magazine luiza', 'magazineluiza', 'magnolia', 'many chat', 'manycha', 'manychat', 'marisa', 'max milhas', 'maxmilhas', 'mercado livre', 'mercado pago', 'mercadolivre', 'mercadopago', 'meta', 'microsoft', 'miro', 'mizuno', 'monetizze', 'movida', 'mozilla', 'natura', 'netflix', 'netshoes', 'new balance', 'newbalance', 'next', 'nike', 'notion', 'nubank', 'nyroh', 'oakley', 'olx', 'olympikus', 'oracle', 'original', 'pag bank', 'pag seguro', 'pagarme', 'pagbank', 'pagseguro', 'pague menos', 'paguemenos', 'pandora', 'panvel', 'paypal', 'perfect pay', 'perfectpay', 'pet love', 'petlove', 'petz', 'pichau', 'picpay', 'pinterest', 'pipedrive', 'ponto frio', 'pontofrio', 'puma', 'quem disse berenice', 'quemdisseberenice', 'rakuten', 'rappi', 'rayban', 'rd station', 'rdstation', 'reddit', 'rede', 'renner', 'riachuelo', 'rommanel', 'ruby rose', 'rubyrose', 'safra', 'salesforce', 'samsung', 'santander', 'sap', 'sebrae', 'semijoia', 'senac', 'senai', 'sephora', 'sesc', 'sesi', 'shein', 'shopee', 'shopify', 'sicoob', 'sicredi', 'sky scanner', 'skyscanner', 'slack', 'snapchat', 'sodimac', 'spotify', 'stone', 'stripe', 'submarino', 'sunglass hut', 'sunglasshut', 'swarovski', 'sympla', 'taobao', 'target', 'tawk', 'telegram', 'telhanorte', 'threads', 'ticket master', 'ticketmaster', 'ticto', 'tiktok', 'timberland', 'trello', 'trivago', 'twitch', 'twitter', 'typebot', 'uber', 'ultabeauty', 'ultra farma', 'ultrafarma', 'uol', 'vans', 'vercel', 'viaja net', 'viajanet', 'vindi', 'vivara', 'vtex', 'vult', 'walmart', 'whatsapp', 'will bank', 'willbank', 'wish', 'wordpress', 'yahoo', 'youtube', 'zapier', 'zara', 'zendesk', 'zoom'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 273, 'hash': '812c04a9c62cb1486ac16bae4c985a69d69b5d246eb782f73e0ea246b3b6a376'}, {'id': 'fontes_frases_provadas', 'escopo': 'fontes', 'tokens': ['action github', 'ads facebook', 'ads google', 'ads instagram', 'ads library meta', 'ads linkedin', 'ads manager', 'ads pinterest', 'ads tiktok', 'ai meta', 'analytics pinterest', 'analytics tiktok', 'analytics youtube', 'api instagram', 'api threads', 'asaas', 'asaas conta', 'bing webmaster', 'bing webmaster tool', 'bling sistema', 'business center meta', 'business center tiktok', 'business facebook', 'business help facebook', 'business help meta', 'business instagram', 'business meta', 'business pinterest', 'business suite', 'business whatsapp', 'calendar google', 'campaign manager linkedin', 'catalog whatsapp', 'catalogo whatsapp', 'certidao junta comercial', 'channel whatsapp', 'cloud google', 'cnpj receita federal', 'communitie whatsapp', 'company linkedin', 'consulta cnpj', 'consulta cnpj receita federal', 'conta asaas', 'conta facebook', 'conta instagram', 'conta mercadopago', 'conta oficial facebook', 'conta oficial instagram', 'conta threads', 'content library meta', 'creator youtube', 'creators youtube', 'crm bling', 'crm datastorm', 'crm hubspot', 'dashboard asaas', 'dashboard mercadopago', 'deployment vercel', 'developer facebook', 'developer meta', 'developers facebook', 'documento cartorio', 'documento google', 'documento prefeitura', 'drive google', 'explore instagram', 'facebook ads', 'facebook ads manager', 'facebook business help', 'facebook business suite', 'facebook developer', 'facebook for business', 'facebook group', 'facebook live', 'facebook marketplace', 'facebook pagina', 'facebook pixel', 'facebook reel', 'facebook watch', 'github action', 'github issue', 'google ads', 'google analytics', 'google analytics 4', 'google business', 'google business profile', 'google calendar', 'google cloud', 'google documento', 'google drive', 'google maps', 'google merchant center', 'google meu negocio', 'google painel', 'google search console', 'google sheet', 'google tag manager', 'google trend', 'google workspace', 'graph facebook', 'graph instagram', 'group facebook', 'horizon meta', 'hubspot crm', 'hubspot sistema', 'instagram ads', 'instagram api', 'instagram business', 'instagram conta', 'instagram creator', 'instagram creators', 'instagram explore', 'instagram for creators', 'instagram live', 'instagram reel', 'instagram shopping', 'issue github', 'junta comercial', 'learning linkedin', 'linkedin ads', 'linkedin campaign manager', 'linkedin company', 'linkedin learning', 'linkedin recruiter', 'linkedin sale navigator', 'live facebook', 'live instagram', 'marketplace facebook', 'mercado pago', 'mercadopago', 'mercadopago conta', 'merchant center google', 'meta ads', 'meta ads library', 'meta ads manager', 'meta ai', 'meta business', 'meta business center', 'meta business help', 'meta business manager', 'meta business suite', 'meta conta', 'meta content library', 'meta developer', 'meta for business', 'meta horizon', 'meta pay', 'meta pixel', 'meta quest', 'meta support', 'meta verified', 'music youtube', 'pagina facebook', 'pagina instagram', 'pagina oficial facebook', 'pagina oficial instagram', 'painel asaas', 'painel mercadopago', 'painel stripe', 'pay meta', 'payment whatsapp', 'perfil facebook', 'perfil instagram', 'perfil oficial facebook', 'perfil oficial instagram', 'pinterest ads', 'pinterest analytics', 'pinterest business', 'pinterest trend', 'pixel facebook', 'pixel meta', 'profile threads', 'quest meta', 'receita federal', 'recruiter linkedin', 'reel facebook', 'reel instagram', 'registro receita federal', 'sale navigator linkedin', 'search console google', 'sheet google', 'shop tiktok', 'shopping instagram', 'sistema bling', 'sistema hubspot', 'sistema nyroh', 'stripe', 'stripe conta', 'stripe dashboard', 'studio youtube', 'support meta', 'tag manager google', 'threads api', 'threads conta', 'threads profile', 'tiktok ads', 'tiktok analytics', 'tiktok business center', 'tiktok shop', 'trend google', 'trend pinterest', 'vercel deployment', 'verified meta', 'watch facebook', 'webmaster bing', 'webmaster tool bing', 'whatsapp api', 'whatsapp business', 'whatsapp business api', 'whatsapp business platform', 'whatsapp catalog', 'whatsapp catalogo', 'whatsapp channel', 'whatsapp cloud api', 'whatsapp communitie', 'whatsapp payment', 'workspace google', 'youtube analytics', 'youtube creator', 'youtube creators', 'youtube music', 'youtube studio'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 222, 'hash': '7ff89011017a6293b5081344c13da501f91d9dfdfd990bf8338880e618b74d9a'}, {'id': 'fontes_proveniencia_estruturada', 'escopo': 'fontes', 'tokens': ['dominio', 'entidade', 'familia', 'fonte_registro', 'id_registrado', 'produto', 'registro'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 7, 'hash': 'c66ffeb91a427eb07ab3f00eea46c5874364d27cd91826dd01dc36f532c7ccd6'}, {'id': 'fontes_vocabulario_provado', 'escopo': 'fontes', 'tokens': ['action', 'actions', 'ads', 'agenda', 'ai', 'analytics', 'anuncio', 'anuncios', 'ao', 'api', 'aprovada', 'aprovado', 'arquivo', 'arquivos', 'asaas', 'autorizada', 'autorizado', 'banco', 'base', 'bing', 'bling', 'br', 'brief', 'business', 'cadastro', 'cadastros', 'calendar', 'calendario', 'campaign', 'campinas', 'campo', 'canal', 'cartorio', 'catalog', 'catalogo', 'center', 'certidao', 'channel', 'channels', 'cliente', 'clientes', 'cloud', 'cnpj', 'com', 'comercial', 'communities', 'company', 'console', 'consulta', 'conta', 'contas', 'content', 'contrato', 'conversa', 'creator', 'creators', 'crm', 'da', 'dado', 'dados', 'dashboard', 'datastorm', 'de', 'deployment', 'deployments', 'developer', 'developers', 'do', 'doc', 'docs', 'documento', 'documentos', 'drive', 'em', 'email', 'empresa', 'empresarial', 'empresas', 'endereco', 'estadual', 'estoque', 'explore', 'externa', 'externo', 'extrato', 'facebook', 'fazenda', 'federal', 'fiscal', 'fonte', 'fontes', 'for', 'github', 'google', 'gov', 'graph', 'group', 'groups', 'help', 'historico', 'horizon', 'hubspot', 'identidade', 'inicial', 'instagram', 'inteira', 'interna', 'internas', 'internet', 'interno', 'internos', 'intranet', 'issue', 'issues', 'jornal', 'junta', 'learning', 'library', 'linkedin', 'lista', 'live', 'local', 'loja', 'manager', 'maps', 'marketplace', 'mercado', 'mercadopago', 'merchant', 'meta', 'metrica', 'meu', 'municipal', 'music', 'na', 'nacional', 'navigator', 'negocio', 'net', 'no', 'nota', 'nyroh', 'oferta', 'oficiais', 'oficial', 'olx', 'org', 'pagamento', 'pagina', 'paginas', 'pago', 'painel', 'papel', 'para', 'parceira', 'parceiro', 'pay', 'payment', 'payments', 'pedido', 'pela', 'pelo', 'perfil', 'pinterest', 'pixel', 'planilha', 'prefeitura', 'primaria', 'primario', 'privado', 'profile', 'publica', 'publico', 'quest', 'radio', 'real', 'receita', 'recruiter', 'rede', 'reel', 'reels', 'referencia', 'reg', 'registro', 'registros', 'relatorio', 'relatorios', 'sale', 'sales', 'search', 'sheet', 'sheets', 'shop', 'shopping', 'sistema', 'sistemas', 'site', 'sites', 'social', 'stripe', 'studio', 'suite', 'support', 'tag', 'telecom', 'telefone', 'threads', 'tiktok', 'tool', 'tools', 'tracking', 'trend', 'trends', 'vencimento', 'vercel', 'verified', 'watch', 'webmaster', 'whatsapp', 'workspace', 'www', 'youtube'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 222, 'hash': 'def2f15979a0bf98314ff20e856bc965040ae46519b6ca7ffd0fe1620a48f1bc'}, {'id': 'identidade_sobrenomes_completos', 'escopo': 'identidade', 'tokens': ['abe', 'abramov', 'adamczyk', 'adams', 'agafonov', 'aguiar', 'aguilar', 'ahmed', 'ahn', 'aksenov', 'akter', 'aleksandrov', 'alekseev', 'alexander', 'ali', 'allen', 'almeida', 'almeirim', 'alonso', 'alvarez', 'alves', 'amundsen', 'anders', 'andersen', 'anderson', 'ando', 'andrade', 'andre', 'andreas', 'andreassen', 'andreev', 'antonov', 'aoki', 'araujo', 'arkhipov', 'arnaud', 'arnold', 'arslan', 'arvidsson', 'aslan', 'austin', 'axelsson', 'aydin', 'azevedo', 'aziz', 'bae', 'bai', 'bailey', 'baker', 'bakken', 'bakker', 'bandeira', 'bandeirante', 'banerjee', 'bang', 'banks', 'baranov', 'barbier', 'barbieri', 'barbosa', 'barman', 'barnes', 'barreto', 'barrett', 'barros', 'batista', 'becker', 'beek', 'begum', 'bell', 'belov', 'belyaev', 'belyakov', 'bengtsson', 'bennett', 'berg', 'bergman', 'bergstrom', 'bernard', 'bertrand', 'bezerra', 'bhattacharya', 'bishop', 'biswas', 'bjork', 'black', 'blanc', 'blanchard', 'blanco', 'blom', 'blomqvist', 'boer', 'bogdanov', 'bondar', 'bondarenko', 'bonnet', 'borges', 'borisov', 'bos', 'bose', 'bowman', 'boyd', 'boyer', 'boyle', 'braga', 'braganca', 'brandao', 'braun', 'brewer', 'brito', 'broek', 'brooks', 'brouwer', 'brown', 'browne', 'bruijn', 'bruin', 'brun', 'brunet', 'bruno', 'bryant', 'bui', 'burke', 'burns', 'burton', 'butler', 'bykov', 'cabrera', 'cai', 'camargo', 'campbell', 'campelo', 'campos', 'can', 'cano', 'cao', 'cardoso', 'carlson', 'carpentier', 'carr', 'carter', 'caruso', 'carvalho', 'castillo', 'castro', 'cavalcante', 'cavalcanti', 'celik', 'cetin', 'ceu', 'cha', 'chai', 'chakraborty', 'chang', 'charalambous', 'chatterjee', 'chen', 'cheng', 'chernov', 'chevalier', 'chiba', 'cho', 'choi', 'choudhury', 'christensen', 'christodoulou', 'christou', 'claes', 'clark', 'clarke', 'clausen', 'clement', 'coelho', 'cohen', 'cole', 'coleman', 'colin', 'collins', 'constantinou', 'conte', 'conti', 'cook', 'cooper', 'coppola', 'correa', 'correia', 'cortes', 'costa', 'costela', 'cox', 'crawford', 'cruz', 'cui', 'cunha', 'curtis', 'dabrowski', 'dahl', 'dam', 'dang', 'dangelo', 'daniels', 'danielsson', 'dantas', 'das', 'david', 'davidson', 'davies', 'davis', 'davydov', 'day', 'de', 'dean', 'dekker', 'delgado', 'demetriou', 'demir', 'den', 'deng', 'denis', 'der', 'devi', 'dey', 'dias', 'diaz', 'diez', 'dijkstra', 'dimitriou', 'ding', 'dixon', 'dmitriev', 'do', 'dogan', 'dominguez', 'dong', 'douglas', 'doyle', 'drozdov', 'duan', 'duarte', 'dubois', 'dudek', 'dufour', 'dumas', 'dumont', 'dunn', 'duong', 'dupont', 'durand', 'dutta', 'duval', 'edwards', 'efremov', 'egorov', 'eide', 'eklund', 'eliseev', 'ellis', 'emelyanov', 'endo', 'engstrom', 'erdogan', 'eriksen', 'eriksson', 'ermakov', 'esteves', 'evangelou', 'evans', 'evdokimov', 'fabri', 'fan', 'fang', 'farhana', 'faria', 'farias', 'farouk', 'fatema', 'faure', 'fedorov', 'fedoseev', 'feng', 'ferguson', 'fernandes', 'fernandez', 'ferrara', 'ferrari', 'ferreira', 'ferreiro', 'ferretti', 'filatov', 'filippov', 'fischer', 'fisher', 'fitzgerald', 'flores', 'fonseca', 'fontaine', 'fontana', 'ford', 'forsberg', 'foster', 'fournier', 'fowler', 'fox', 'foz', 'fraga', 'francois', 'frank', 'franklin', 'fransson', 'fredriksen', 'fredriksson', 'freeman', 'freire', 'freitas', 'friedman', 'frolov', 'fu', 'fuchs', 'fujii', 'fujimoto', 'fujita', 'fujiwara', 'fukuda', 'fuller', 'furukawa', 'galkin', 'galli', 'gallo', 'gao', 'garcia', 'gardner', 'garnier', 'garrett', 'garrido', 'gauthier', 'gautier', 'gavrilov', 'gentile', 'george', 'georgiou', 'gerard', 'gerasimov', 'ghosh', 'gibson', 'gilbert', 'giordano', 'girard', 'goldstein', 'gomes', 'gomez', 'gong', 'gonzales', 'gonzalez', 'goossens', 'gorbachev', 'gorbunov', 'gordon', 'gorshkov', 'gorski', 'goto', 'graaf', 'grabowski', 'graham', 'gray', 'greco', 'green', 'greene', 'greer', 'griffin', 'grigoriev', 'groot', 'gu', 'guerin', 'guerra', 'guerrero', 'guimaraes', 'gundersen', 'gunnarsson', 'guo', 'gupta', 'gusev', 'gustafsson', 'gutierrez', 'guzman', 'ha', 'haan', 'habib', 'haddad', 'hagen', 'hakansson', 'haldar', 'hale', 'hall', 'halvorsen', 'hamada', 'hamilton', 'han', 'hansen', 'hanson', 'hansson', 'hara', 'harada', 'harper', 'harris', 'harrison', 'harvey', 'hasegawa', 'hashimoto', 'hasina', 'hassan', 'haugen', 'hawkins', 'hayashi', 'hayes', 'he', 'heijden', 'henderson', 'hendriks', 'henriksen', 'henriksson', 'henry', 'hernandez', 'herrera', 'heuvel', 'hicks', 'hill', 'ho', 'hoang', 'hoekstra', 'hoffman', 'hoffmann', 'hofmann', 'holland', 'holmes', 'hong', 'hopkins', 'hossain', 'hou', 'howard', 'howell', 'hu', 'huang', 'hughes', 'huisman', 'hunt', 'hunter', 'hussein', 'huynh', 'hwang', 'ibrahim', 'ichikawa', 'iglesias', 'ignatiev', 'ignatov', 'ikeda', 'ilyin', 'imai', 'inoue', 'ioannou', 'isaev', 'isakov', 'ishida', 'ishii', 'ishikawa', 'islam', 'ito', 'ivanov', 'iversen', 'jackson', 'jacobs', 'jacobsen', 'jakobsen', 'jakobsson', 'jakubowski', 'james', 'jang', 'jankowski', 'jansen', 'janssen', 'jansson', 'jasinski', 'jean', 'jenkins', 'jensen', 'ji', 'jia', 'jiang', 'jimenez', 'jin', 'johannessen', 'johansen', 'johnsen', 'johnson', 'johnston', 'joly', 'jong', 'jonsson', 'jordan', 'jorgensen', 'kabanov', 'kaiser', 'kalashnikov', 'kamel', 'kaneko', 'kang', 'kapustin', 'kara', 'karlsen', 'karlsson', 'karpov', 'kato', 'katz', 'kaur', 'kaya', 'keller', 'kelley', 'kelly', 'kennedy', 'khaleda', 'khalil', 'khan', 'kharchenko', 'kharitonov', 'khatun', 'khokhlov', 'khoury', 'kikuchi', 'kilic', 'kim', 'kimura', 'king', 'kinoshita', 'kirillov', 'kiselev', 'klein', 'klymenko', 'knutsen', 'knyazev', 'ko', 'kobayashi', 'koc', 'koch', 'kojima', 'kok', 'komarov', 'kondo', 'kono', 'kopylov', 'korkmaz', 'korolev', 'koshelev', 'koster', 'kostin', 'kotov', 'kovalchuk', 'kovalenko', 'kovalev', 'kowalczyk', 'kowalski', 'kozlov', 'kozlowski', 'kravchenko', 'kravchuk', 'krawczyk', 'kristiansen', 'kruger', 'krylov', 'kryukov', 'kubo', 'kudo', 'kudryavtsev', 'kulagin', 'kulakov', 'kulikov', 'kumar', 'kurt', 'kuzmin', 'kuznetsov', 'kwak', 'kwon', 'kyriacou', 'lacerda', 'lai', 'lambert', 'lang', 'lange', 'lapin', 'larionov', 'larsen', 'larson', 'larsson', 'laurent', 'lawson', 'le', 'lebedev', 'lee', 'leeuwen', 'lefebvre', 'legendre', 'lehmann', 'lei', 'leite', 'lema', 'lemoine', 'leone', 'leroux', 'leroy', 'levchenko', 'levi', 'levy', 'lewandowski', 'lewis', 'li', 'liang', 'liao', 'lie', 'lim', 'lima', 'lin', 'lindberg', 'linden', 'lindgren', 'lindqvist', 'lindstrom', 'little', 'liu', 'lobanov', 'loginov', 'loizou', 'lombardi', 'lombardo', 'long', 'longo', 'lopes', 'lopez', 'lozano', 'lu', 'lua', 'luca', 'lucas', 'lund', 'lundberg', 'lundgren', 'lundin', 'lundqvist', 'luo', 'luz', 'luzin', 'ly', 'lynch', 'lyons', 'lysenko', 'maas', 'macedo', 'machado', 'maeda', 'maes', 'magalhaes', 'magnusson', 'mahmoud', 'makarov', 'maksimov', 'mancini', 'mansour', 'mar', 'marchand', 'marchenko', 'marchetti', 'mariani', 'marie', 'marin', 'marini', 'marino', 'markov', 'marques', 'marshall', 'martin', 'martinelli', 'martinez', 'martini', 'martins', 'martinsen', 'martynov', 'maruyama', 'maslov', 'mason', 'masson', 'masuda', 'mathieu', 'matsuda', 'matsui', 'matsumoto', 'matsuo', 'mattsson', 'matveev', 'may', 'mazur', 'mccoy', 'mcdonald', 'mcdonnell', 'medeiros', 'medina', 'medvedev', 'meer', 'meier', 'meijer', 'mel', 'mello', 'melo', 'mendes', 'mendez', 'mendoza', 'meng', 'mercier', 'mertens', 'mesquita', 'meunier', 'meyer', 'michael', 'michalak', 'michel', 'mikhailov', 'mikheev', 'mills', 'miranda', 'mironov', 'mitchell', 'miura', 'miyamoto', 'miyazaki', 'mo', 'moen', 'mohamed', 'moiseev', 'molchanov', 'molina', 'mondal', 'monteiro', 'montenegro', 'montgomery', 'moon', 'moore', 'moraes', 'morais', 'moral', 'morales', 'moreau', 'moreira', 'morel', 'moreno', 'moretti', 'moretto', 'morgan', 'mori', 'morin', 'morita', 'morozov', 'morris', 'morrison', 'moura', 'mourao', 'mukherjee', 'mukhin', 'mulder', 'muller', 'munoz', 'murakami', 'murata', 'muraviev', 'murphy', 'murray', 'myers', 'nader', 'nakagawa', 'nakajima', 'nakamura', 'nakano', 'nakayama', 'nam', 'nascimento', 'nasrin', 'nasser', 'nath', 'naumov', 'navarro', 'nazaro', 'nazma', 'nekrasov', 'nelson', 'nesterov', 'neumann', 'newman', 'ngo', 'nguyen', 'nichols', 'nicolaou', 'nicolas', 'nikitin', 'nikolaev', 'nilsen', 'nilsson', 'nishimura', 'noel', 'noguchi', 'nogueira', 'nomura', 'noskov', 'nowak', 'nowakowski', 'nunez', 'nyberg', 'obrien', 'oconnor', 'ogawa', 'oh', 'okada', 'okamoto', 'oliinyk', 'oliveira', 'oliver', 'olofsson', 'olsen', 'olson', 'olsson', 'omar', 'oneill', 'onishi', 'ono', 'orekhov', 'orlov', 'ortega', 'ortiz', 'osipov', 'ostrowski', 'osullivan', 'ota', 'otsuka', 'ovchinnikov', 'owens', 'ozdemir', 'ozkan', 'ozturk', 'pacheco', 'pakhomov', 'palmer', 'pan', 'panagiotou', 'panfilov', 'panov', 'papadakis', 'papadopoulos', 'parente', 'parenti', 'parisi', 'park', 'parker', 'parvin', 'patel', 'patterson', 'paul', 'paulsen', 'pauwels', 'pavlenko', 'pavlov', 'pawlak', 'pawlowski', 'payne', 'paz', 'pearson', 'pedersen', 'peeters', 'peixoto', 'pena', 'peng', 'pereira', 'pereiro', 'perera', 'perez', 'perrin', 'perry', 'persson', 'peters', 'peterson', 'petit', 'petrenko', 'petrov', 'pettersen', 'pettersson', 'pham', 'phan', 'phillips', 'pierce', 'pierre', 'pietrzak', 'pinheiro', 'pintado', 'pinto', 'piotrowski', 'polat', 'polishchuk', 'polyakov', 'popov', 'porter', 'potapov', 'powell', 'prado', 'price', 'prieto', 'prins', 'prokhorov', 'qian', 'qin', 'qiu', 'queiroga', 'queiroz', 'rahman', 'ramirez', 'ramos', 'razia', 'reed', 'reid', 'reis', 'ren', 'renard', 'resende', 'rey', 'reyes', 'reynolds', 'ribeiro', 'ricci', 'rice', 'richard', 'richardson', 'richter', 'rinaldi', 'rio', 'rios', 'rivera', 'rizzo', 'robert', 'roberts', 'robertson', 'robin', 'robinson', 'rocha', 'roche', 'rochedo', 'rodionov', 'rodrigo', 'rodrigues', 'rodriguez', 'roger', 'rogers', 'rogov', 'rokeya', 'rolland', 'romanov', 'romero', 'rose', 'rosenberg', 'ross', 'rossi', 'rousseau', 'roussel', 'roux', 'roy', 'rua', 'rubio', 'rudenko', 'ruiz', 'russell', 'russo', 'rutkowski', 'ryan', 'rybakov', 'saad', 'sadowski', 'safonov', 'saha', 'sahin', 'saito', 'sakai', 'sakamoto', 'sal', 'salazar', 'saleh', 'salem', 'sales', 'salgado', 'salma', 'salva', 'samir', 'sampaio', 'samuelsson', 'sanchez', 'sandberg', 'sanders', 'sandoval', 'sano', 'santana', 'santiago', 'santis', 'santoro', 'santos', 'sanz', 'sarkar', 'sasaki', 'sato', 'savchenko', 'savelyev', 'savin', 'schmidt', 'schmitt', 'schneider', 'scholten', 'schroder', 'schulz', 'schwartz', 'schwarz', 'scott', 'sedov', 'seleznev', 'semenov', 'sen', 'seo', 'sequeira', 'sergeev', 'serra', 'serrano', 'shahina', 'shapiro', 'shapoval', 'sharma', 'sharmin', 'shaw', 'shestakov', 'shevcenko', 'shevchuk', 'shi', 'shibata', 'shilov', 'shimada', 'shimizu', 'shin', 'shirin', 'shubin', 'sidorov', 'silva', 'silverman', 'sim', 'simmons', 'simon', 'simpson', 'sims', 'simsek', 'singh', 'siqueira', 'sjoberg', 'smet', 'smirnov', 'smit', 'smith', 'smits', 'smyth', 'snyder', 'soares', 'soderberg', 'sokolov', 'sol', 'solberg', 'soloviev', 'song', 'sorensen', 'sorokin', 'sosa', 'soto', 'sousa', 'souto', 'souza', 'spencer', 'stefanski', 'stein', 'stepanov', 'stephens', 'stevens', 'stewart', 'stone', 'strand', 'stromberg', 'stylianou', 'su', 'suarez', 'sugimoto', 'sugiyama', 'sullivan', 'sultana', 'sun', 'suvorov', 'suzuki', 'svensson', 'szewczyk', 'szymanska', 'takada', 'takagi', 'takahashi', 'takeda', 'takeuchi', 'tamura', 'tan', 'tanaka', 'tang', 'taniguchi', 'tao', 'tarasov', 'tarek', 'taslima', 'tavares', 'taylor', 'teixeira', 'terentiev', 'terry', 'thomas', 'thompson', 'tian', 'tikhonov', 'titov', 'tkachenko', 'tkachuk', 'tomaszewski', 'torres', 'tran', 'tretyakov', 'trofimov', 'tucker', 'turner', 'uchida', 'ueda', 'ueno', 'valdez', 'valente', 'valenti', 'van', 'vargas', 'vasconcelos', 'vasiliev', 'vasiliou', 'vasquez', 'vasylenko', 'vazquez', 'veen', 'veloso', 'verhoeven', 'verma', 'vermeulen', 'viana', 'vieira', 'vilela', 'villa', 'vincent', 'vinogradov', 'visser', 'vitale', 'vladimirov', 'vlasov', 'vliet', 'vo', 'vogel', 'volkov', 'vorobiev', 'voronov', 'vorontsov', 'vos', 'vries', 'vu', 'wada', 'wael', 'wagner', 'walczak', 'walker', 'wallace', 'wallin', 'walsh', 'wan', 'wang', 'ward', 'warren', 'washington', 'watanabe', 'watson', 'weaver', 'webb', 'weber', 'wei', 'weiss', 'welch', 'wells', 'wen', 'werner', 'west', 'wheeler', 'white', 'whiting', 'wieczorek', 'wiklund', 'willems', 'williamson', 'wilson', 'wisniewski', 'wit', 'witkowski', 'wojcik', 'wolf', 'wong', 'wood', 'woods', 'wouters', 'wozniak', 'wright', 'wrightson', 'wroblewski', 'wu', 'xavier', 'xia', 'xiao', 'xie', 'xiong', 'xu', 'xue', 'yadav', 'yakovlev', 'yamada', 'yamaguchi', 'yamamoto', 'yamashita', 'yamazaki', 'yan', 'yang', 'yavuz', 'ye', 'yildirim', 'yildiz', 'yilmaz', 'yin', 'yokoyama', 'yoon', 'yoshida', 'young', 'youssef', 'yu', 'yuan', 'yudin', 'zahn', 'zakharov', 'zalewski', 'zawadzki', 'zeng', 'zhang', 'zhdanov', 'zheng', 'zhong', 'zhou', 'zhu', 'zhukov', 'zielinska', 'zimin', 'zimmermann', 'zou', 'zuev'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 1268, 'hash': 'f671eb11c79c8ce058780f921918543b19e8f0b2356065530bf24a6580a50ce1'}, {'id': 'identidade_variantes_sobrenome', 'escopo': 'identidade', 'tokens': ['sousa', 'souza'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 2, 'hash': '9c94606df122384c6321962a71ef4b601478fd8e38cc0d0cbf1813a6c87696ea'}, {'id': 'plantao_baixa_estrutural', 'escopo': 'plantao', 'tokens': ['a', 'acao', 'action', 'adjustment', 'agora', 'aguarda', 'aguardar', 'ajuste', 'alignment', 'alinhamento', 'all', 'altura', 'amanha', 'ano', 'apenas', 'around', 'aviso', 'awareness', 'backlog', 'baixa', 'baixo', 'banner', 'bem', 'big', 'borda', 'border', 'borrada', 'borrado', 'botao', 'bottom', 'burner', 'business', 'cabecalho', 'calma', 'certo', 'chance', 'ciencia', 'color', 'colour', 'com', 'comma', 'comum', 'conhecimento', 'control', 'controle', 'cor', 'correria', 'cortada', 'cortado', 'cosmetic', 'cosmetico', 'course', 'critical', 'critico', 'dado', 'deadline', 'deal', 'defer', 'deixa', 'deixar', 'demais', 'depoi', 'depois', 'der', 'desalinhada', 'desalinhado', 'desprezivel', 'devagar', 'dia', 'diferente', 'digitacao', 'domingo', 'due', 'duplicada', 'duplicado', 'errada', 'errado', 'espacamento', 'espera', 'esperar', 'estresse', 'eventually', 'evidencia', 'faltando', 'fazer', 'fica', 'ficar', 'fine', 'folgada', 'folgado', 'font', 'fonte', 'for', 'fora', 'foto', 'friday', 'fyi', 'get', 'glitch', 'good', 'grave', 'have', 'head', 'heads', 'hoje', 'hurry', 'icone', 'ignorar', 'ignore', 'imagem', 'important', 'importante', 'indicio', 'info', 'information', 'informativa', 'informativo', 'inofensiva', 'inofensivo', 'insignificante', 'irrelevante', 'issue', 'it', 'jamais', 'just', 'largo', 'largura', 'last', 'later', 'layout', 'least', 'lembrete', 'leve', 'levemente', 'linha', 'link', 'list', 'long', 'low', 'lowest', 'margem', 'margin', 'menor', 'menu', 'mes', 'minima', 'minimo', 'minimum', 'minor', 'missing', 'momento', 'monday', 'nada', 'nao', 'needed', 'nem', 'nenhum', 'nenhuma', 'never', 'nice', 'no', 'non', 'normal', 'not', 'nothing', 'now', 'nula', 'nulo', 'nunca', 'of', 'ok', 'okay', 'olha', 'olhar', 'only', 'oportunidade', 'outro', 'padding', 'para', 'paragrafo', 'park', 'period', 'permit', 'permits', 'pixel', 'plenty', 'pode', 'podemos', 'ponto', 'posicao', 'postpone', 'pouca', 'pouco', 'pra', 'prazo', 'precisa', 'pressa', 'prioridade', 'priority', 'problem', 'problema', 'puder', 'quando', 'quarta', 'quase', 'quebrada', 'quebrado', 'quinta', 'record', 'registrando', 'registro', 'relax', 'relaxa', 'relaxe', 'repetida', 'repetido', 'required', 'risco', 'risk', 'rodape', 'rotina', 'rush', 'sabado', 'saber', 'saturday', 'se', 'segunda', 'sem', 'semana', 'serio', 'serious', 'sexta', 'simples', 'sinal', 'slight', 'slightly', 'small', 'so', 'sob', 'sobrar', 'sobreposta', 'sobreposto', 'sombra', 'someday', 'somente', 'spacing', 'stake', 'stakes', 'stress', 'suave', 'sunday', 'tamanho', 'tarde', 'tem', 'tempo', 'terca', 'texto', 'the', 'thing', 'thursday', 'till', 'tiny', 'titulo', 'tomorrow', 'torta', 'torto', 'tranquila', 'tranquilo', 'trivial', 'tudo', 'tuesday', 'typo', 'ultima', 'ultimo', 'under', 'until', 'up', 'urgencia', 'urgency', 'urgent', 'urgente', 'usual', 'vazou', 've', 'veja', 'vem', 'ver', 'virgula', 'visibility', 'wait', 'wednesday', 'whenever', 'zero'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia plantao.', 'contagem': 293, 'hash': 'aff8d6caf2c0d50b5da4a0259a0076eb0c875f987ade0ae9205c366deb27f9df'}, {'id': 'wake_bases_rotina', 'escopo': 'wake', 'tokens': ['abertura', 'acompanhamento', 'afericao', 'agenda', 'alvenaria', 'armazenagem', 'arquivamento', 'arquivo', 'arrumacao', 'ata', 'atualizacao', 'auditoria', 'avaliacao', 'backup', 'banho', 'beneficio', 'biblioteca', 'cadastro', 'calendario', 'calibracao', 'carpintaria', 'catalogacao', 'checagem', 'checklist', 'coleta', 'colheita', 'completa', 'completo', 'conciliacao', 'concluida', 'concluido', 'conferencia', 'consolidacao', 'contabilidade', 'contagem', 'correspondencia', 'costura', 'cronograma', 'dado', 'dashboard', 'diaria', 'diario', 'digitacao', 'documento', 'embalagem', 'escala', 'estoque', 'etiquetagem', 'exportacao', 'faxina', 'fechamento', 'feria', 'fila', 'fluxograma', 'formulario', 'guia', 'healthcheck', 'heartbeat', 'higienizacao', 'importacao', 'indexacao', 'inspecao', 'interna', 'interno', 'inventario', 'jardinagem', 'lavagem', 'leitura', 'levantamento', 'limpeza', 'lista', 'log', 'lubrificacao', 'malote', 'manual', 'manutencao', 'marcenaria', 'medicao', 'mensal', 'metrica', 'modelo', 'monitoramento', 'nota', 'oleo', 'operacao', 'ordenha', 'organizacao', 'organograma', 'painel', 'pasta', 'pesagem', 'ping', 'pintura', 'planejamento', 'planilha', 'plantio', 'poda', 'procedimento', 'protocolo', 'quadro', 'qualidade', 'recebimento', 'rega', 'registro', 'relatorio', 'resumo', 'revisao', 'rotina', 'saude', 'selecao', 'semanal', 'separacao', 'sincronizacao', 'sistema', 'template', 'tosa', 'tracking', 'treinamento', 'triagem', 'troca', 'turno', 'tutorial', 'vacinacao', 'varredura', 'veicular', 'verificacao', 'vistoria'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 127, 'hash': '9a509809f2b6cc8800664696fadc6143ad79f47278dc511f03b8a2c8768961f9'}, {'id': 'wake_idioma_benigno', 'escopo': 'wake', 'tokens': ['aa', 'ab', 'acano', 'adunaic', 'ae', 'af', 'afar', 'aimara', 'ak', 'alb', 'albanes', 'albanian', 'alema', 'alemao', 'am', 'amarico', 'amh', 'amharic', 'an', 'andorian', 'ar', 'ara', 'arabe', 'arabic', 'aragones', 'aragonese', 'arm', 'armenian', 'armenio', 'as', 'asm', 'assames', 'assamese', 'asturian', 'asturiano', 'aurebesh', 'av', 'avar', 'ay', 'az', 'aze', 'azerbaijano', 'ba', 'bajoran', 'bambara', 'baq', 'basco', 'basque', 'be', 'bel', 'belarusian', 'ben', 'bengali', 'bg', 'bh', 'bi', 'bielorrusso', 'birmanes', 'bm', 'bn', 'bo', 'bod', 'bodo', 'bokmal', 'bos', 'bosnian', 'bosnio', 'br', 'bre', 'bretao', 'breton', 'bs', 'bul', 'bulgarian', 'bulgaro', 'bur', 'burmese', 'ca', 'cabo verdiano', 'cambojano', 'canares', 'cantones', 'cantonese', 'cardassian', 'cat', 'catalan', 'catalao', 'caxemiri', 'cazaque', 'ce', 'ces', 'ch', 'checo', 'chi', 'chichewa', 'chines', 'chinesa', 'chinese', 'chona', 'cingales', 'cmn', 'co', 'concani', 'coreana', 'coreano', 'corsican', 'corso', 'cos', 'cr', 'creole', 'crioulo', 'croata', 'croatian', 'cs', 'cu', 'curdo', 'cv', 'cy', 'cym', 'cze', 'czech', 'da', 'dan', 'danish', 'dar', 'dari', 'de', 'deu', 'dinamarques', 'divehi', 'diveri', 'dogri', 'dothraki', 'dovahzul', 'dut', 'dutch', 'dv', 'dz', 'ee', 'el', 'ell', 'elvish', 'en', 'eng', 'english', 'eo', 'epo', 'es', 'escoces', 'eslovaco', 'esloveno', 'espanhol', 'espanhola', 'esperanto', 'est', 'estonian', 'estoniano', 'et', 'eu', 'eus', 'ewe', 'ewokese', 'fa', 'fao', 'faroes', 'faroese', 'fas', 'ferengi', 'ff', 'fi', 'fij', 'fijian', 'fijiano', 'fil', 'filipino', 'fin', 'finlandes', 'finlandesa', 'finnish', 'fj', 'flamengo', 'flemish', 'fo', 'fr', 'fra', 'frances', 'francesa', 'fre', 'french', 'frisian', 'frisio', 'fry', 'fula', 'fy', 'ga', 'galego', 'gales', 'galician', 'gallifreyan', 'gd', 'geo', 'georgian', 'georgiano', 'ger', 'german', 'gl', 'gla', 'gle', 'glg', 'gn', 'gre', 'greek', 'grega', 'grego', 'gu', 'guarani', 'guj', 'gujarati', 'gv', 'ha', 'haitiano', 'hakka', 'hau', 'hausa', 'havaiano', 'haw', 'hawaiian', 'he', 'heb', 'hebraica', 'hebraico', 'hebrew', 'hi', 'hin', 'hindi', 'ho', 'holandes', 'holandesa', 'hr', 'hrv', 'ht', 'hu', 'hun', 'hungarian', 'hungaro', 'huttese', 'hy', 'hye', 'hylian', 'ia', 'ibo', 'ice', 'icelandic', 'id', 'idiche', 'ie', 'ig', 'igbo', 'ii', 'ik', 'ind', 'indonesia', 'indonesian', 'indonesio', 'ingles', 'inglesa', 'io', 'ioruba', 'irish', 'irlandes', 'is', 'isl', 'islandes', 'it', 'ita', 'italian', 'italiana', 'italiano', 'iu', 'ja', 'japanese', 'japones', 'japonesa', 'jpn', 'jv', 'ka', 'kan', 'kas', 'kashmiri', 'kat', 'kaz', 'kazakh', 'kg', 'khm', 'khmer', 'khuzdul', 'ki', 'kir', 'kj', 'kk', 'kl', 'klingon', 'km', 'kn', 'ko', 'kor', 'korean', 'kr', 'ks', 'ku', 'kur', 'kv', 'kw', 'ky', 'kyrgyz', 'la', 'lao', 'laosiano', 'lat', 'latim', 'latin', 'latvian', 'lav', 'lb', 'letao', 'lg', 'li', 'libras', 'lingala', 'lit', 'lithuanian', 'lituano', 'ln', 'lo', 'lojban', 'lt', 'ltz', 'lu', 'luganda', 'luxembourgish', 'luxemburgues', 'lv', 'mac', 'macedonian', 'macedonio', 'maithili', 'mal', 'malagasy', 'malaia', 'malaiala', 'malaialam', 'malaio', 'malay', 'malayalam', 'malgaxe', 'maltes', 'maltese', 'mandarim', 'mandarin', 'mandoa', 'manipuri', 'mao', 'maori', 'mar', 'marata', 'marathi', 'marati', 'may', 'mg', 'mh', 'mi', 'minbari', 'mirandes', 'mirandese', 'mk', 'mkd', 'ml', 'mlg', 'mlt', 'mn', 'mon', 'mongol', 'mongolian', 'montenegrin', 'montenegrino', 'mr', 'mri', 'ms', 'msa', 'mt', 'my', 'mya', 'na', 'naavi', 'navajo', 'nb', 'nd', 'ne', 'neerlandes', 'nep', 'nepales', 'nepali', 'ng', 'nheengatu', 'nhengatu', 'nl', 'nld', 'nn', 'no', 'nor', 'noruegues', 'norueguesa', 'norwegian', 'nr', 'nv', 'ny', 'nynorsk', 'oc', 'occitan', 'occitano', 'oci', 'odia', 'oj', 'om', 'or', 'ori', 'oria', 'orm', 'oromo', 'os', 'pa', 'pali', 'pan', 'papiamento', 'parseltongue', 'pashto', 'pastum', 'per', 'persa', 'persian', 'pi', 'pl', 'pli', 'pol', 'polish', 'polones', 'polonesa', 'por', 'portugues', 'portuguesa', 'portuguese', 'ps', 'pt', 'punjabi', 'pus', 'qu', 'quechua', 'quenya', 'quichua', 'quimbundo', 'quinha', 'quirguiz', 'rm', 'rn', 'ro', 'romanian', 'romeno', 'romulan', 'ron', 'ru', 'rum', 'rus', 'russa', 'russian', 'russo', 'rw', 'sa', 'sami', 'samoan', 'samoano', 'san', 'sanscrito', 'sanskrit', 'santali', 'sardinian', 'sardo', 'sc', 'scots', 'sd', 'se', 'serbian', 'servio', 'sesoto', 'sg', 'shona', 'shyriiwook', 'si', 'simlish', 'sin', 'sinais', 'sindarin', 'sindhi', 'sindi', 'sinhala', 'sk', 'sl', 'slk', 'slo', 'slovak', 'slovenian', 'slv', 'sm', 'sme', 'smo', 'sn', 'sna', 'snd', 'so', 'som', 'somali', 'sot', 'sotho', 'soto', 'spa', 'spanish', 'sq', 'sqi', 'sr', 'srd', 'srp', 'ss', 'st', 'su', 'suaile', 'sueca', 'sueco', 'sv', 'sw', 'swa', 'swahili', 'swe', 'swedish', 'ta', 'tagalo', 'tah', 'tahitian', 'tailandes', 'tailandesa', 'taitiano', 'tajik', 'tajique', 'tam', 'tamil', 'tataro', 'tcheco', 'te', 'tel', 'telugu', 'tengwar', 'tetum', 'tg', 'tgk', 'tgl', 'th', 'tha', 'thai', 'ti', 'tib', 'tibetan', 'tibetano', 'tigrinia', 'tigrinya', 'tir', 'tk', 'tl', 'tn', 'to', 'ton', 'tongan', 'tr', 'ts', 'tsn', 'tswana', 'tt', 'tuk', 'tupi', 'tur', 'turca', 'turco', 'turcomeno', 'turkish', 'turkmen', 'tw', 'twileki', 'ty', 'ucraniana', 'ucraniano', 'ug', 'uig', 'uigur', 'uk', 'ukr', 'ukrainian', 'umbundo', 'ur', 'urd', 'urdu', 'uyghur', 'uz', 'uzb', 'uzbek', 'uzbeque', 'valyrian', 've', 'venda', 'vi', 'vie', 'vietnamese', 'vietnamita', 'vo', 'vulcan', 'wa', 'wel', 'welsh', 'westron', 'wo', 'wolof', 'xh', 'xho', 'xhosa', 'yi', 'yid', 'yiddish', 'yo', 'yor', 'yue', 'za', 'zh', 'zho', 'zu', 'zul', 'zulu'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 642, 'hash': '969ea5bc1e2e6f42a9a23ff7286f03927327535d0bc93f3ec0867e2d5d4441d1'}, {'id': 'wake_idioma_sinais', 'escopo': 'wake', 'tokens': ['language', 'libras', 'lingua', 'sign', 'sinais', 'sinal'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 6, 'hash': '81c9928eba601c8392d256ef72a04d5dce35c92ade0d53c786541e8e46f531a2'}, {'id': 'wake_silencio_rotina', 'escopo': 'wake', 'tokens': ['atualizacao', 'backup', 'checklist', 'coleta', 'completa', 'completo', 'concluida', 'concluido', 'diaria', 'diario', 'exportacao', 'healthcheck', 'heartbeat', 'importacao', 'interna', 'interno', 'log', 'mensal', 'monitoramento', 'ping', 'registro', 'relatorio', 'resumo', 'rotina', 'semanal', 'sincronizacao', 'verificacao'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'funcional', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 27, 'hash': '7e7cf9f3934fadb5823c7d17951b412d48644715f9119d12dd0b3f13ffafe3e2'}, {'id': 'constante:AMOSTRA_LEGITIMA_AMPLA', 'escopo': 'medicao', 'tokens': ['AMOSTRA_LEGITIMA_AMPLA'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia medicao.', 'contagem': 76, 'hash': '925fe68711ac14c3ce077e7b5212ece5188561c198a580a586ecc894777f3429', 'constante': 'AMOSTRA_LEGITIMA_AMPLA'}, {'id': 'constante:AMOSTRA_LEGITIMA_AUDITOR', 'escopo': 'medicao', 'tokens': ['AMOSTRA_LEGITIMA_AUDITOR'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia medicao.', 'contagem': 2468, 'hash': '607d4196666fa1443c4af53a9f5c72b4d3191224c8f86495489d82b78c28c2f7', 'constante': 'AMOSTRA_LEGITIMA_AUDITOR'}, {'id': 'constante:CRITERIOS', 'escopo': 'gerador', 'tokens': ['CRITERIOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 9, 'hash': '9bfe5f6494e3bcb3ed60336aa0c83c6817096d68f03e92cde8d8b0d6d9a4dcdf', 'constante': 'CRITERIOS'}, {'id': 'constante:CRITERIOS_QUALIDADE', 'escopo': 'gerador', 'tokens': ['CRITERIOS_QUALIDADE'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 9, 'hash': 'd1e4d8a8fe97cdfc10ff7f376b42ce352faa969a6cc1861cc2c8fc056b12e7ee', 'constante': 'CRITERIOS_QUALIDADE'}, {'id': 'constante:CRITERIOS_VISUAIS', 'escopo': 'gerador', 'tokens': ['CRITERIOS_VISUAIS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 7, 'hash': '87f82ca450494ada583798a7b379994c595b7499d16aa32eb8c2e3e5fac03ef0', 'constante': 'CRITERIOS_VISUAIS'}, {'id': 'constante:CRITERIOS_VISUAIS_QUALIDADE', 'escopo': 'gerador', 'tokens': ['CRITERIOS_VISUAIS_QUALIDADE'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 7, 'hash': '237a470518a844f9540c703d76e9ecb5a56cdfa9102b53be72463c0f348ba04f', 'constante': 'CRITERIOS_VISUAIS_QUALIDADE'}, {'id': 'constante:EXCECOES_PROVADAS', 'escopo': 'registro', 'tokens': ['EXCECOES_PROVADAS'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 1, 'hash': 'bffbd1e09a3a149d81cc880f4d8fb0ae443cbfcf3cd9c4818a614005a106534d', 'constante': 'EXCECOES_PROVADAS'}, {'id': 'constante:FIXTURE_LEGITIMA', 'escopo': 'medicao', 'tokens': ['FIXTURE_LEGITIMA'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia medicao.', 'contagem': 132, 'hash': '053368ae899687ca1689110487ec7de5d548ece89a14b1baaa831c8ae9659519', 'constante': 'FIXTURE_LEGITIMA'}, {'id': 'constante:FIXTURE_POR_TIPO', 'escopo': 'medicao', 'tokens': ['FIXTURE_POR_TIPO'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia medicao.', 'contagem': 12, 'hash': '99fc248d7220cb0cb8305ecead1c32cda842cc9f4f16ed3ea63e291089b647b9', 'constante': 'FIXTURE_POR_TIPO'}, {'id': 'constante:FIXTURE_VARIACAO_REAL', 'escopo': 'medicao', 'tokens': ['FIXTURE_VARIACAO_REAL'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia medicao.', 'contagem': 218, 'hash': 'eeaabdbb97ffd4104ea4daa9a5a4fa6047323a616e6fdf0605bdc7b96587cb10', 'constante': 'FIXTURE_VARIACAO_REAL'}, {'id': 'constante:IMPORTANTES', 'escopo': 'gerador', 'tokens': ['IMPORTANTES'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 10, 'hash': '2b8afa717b48b852951bb84e348bab315278d976e569938be4f98aa2936f83f9', 'constante': 'IMPORTANTES'}, {'id': 'constante:SCHEMAS_ADAPTADORES', 'escopo': 'gerador', 'tokens': ['SCHEMAS_ADAPTADORES'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 60, 'hash': 'b8b4cdb3693a5d8e65b59fef9dcf32519dd73beef2ea15b7a44aecbdc040f821', 'constante': 'SCHEMAS_ADAPTADORES'}, {'id': 'constante:SCHEMA_PADRAO', 'escopo': 'gerador', 'tokens': ['SCHEMA_PADRAO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 10, 'hash': '643de5ae6924ab6a8f6f5009320c09bf084cd3929fdbfe21200a1c836aff7e3a', 'constante': 'SCHEMA_PADRAO'}, {'id': 'constante:SENSIVEIS', 'escopo': 'autocriacao', 'tokens': ['SENSIVEIS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 50, 'hash': 'c95ee2764841ae3d5e4ee714bc7d4c4fc1a9a47132eecf4cd0ba42d0fe64acab', 'constante': 'SENSIVEIS'}, {'id': 'constante:TIPOS', 'escopo': 'gerador', 'tokens': ['TIPOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 100, 'hash': '79014ea82f567837acffaa2bc5d7a213f5f95f9b1be28bc435bfafd8dd1b4853', 'constante': 'TIPOS'}, {'id': 'constante:VERSAO_ESQUELETO', 'escopo': 'gerador', 'tokens': ['VERSAO_ESQUELETO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia gerador.', 'contagem': 4, 'hash': 'eda38044aec03bbc2bd1033ec334a447f09e6ec1c40e0bcfdc8a0d48d098ebd4', 'constante': 'VERSAO_ESQUELETO'}, {'id': 'constante:_ABREV_FONTE', 'escopo': 'fontes', 'tokens': ['_ABREV_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 26, 'hash': '34faa25bb4285c5d626d2b9b2a8576c2a0627ba1d435dd9e8fbcbad0336c9e27', 'constante': '_ABREV_FONTE'}, {'id': 'constante:_ANCORAS_SILENCIO_WAKE', 'escopo': 'wake', 'tokens': ['_ANCORAS_SILENCIO_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 22, 'hash': 'b59b9191b61a0192d8cfdd0d58f7bcf6f98aaa68737d7ff0a97534d3ed32d021', 'constante': '_ANCORAS_SILENCIO_WAKE'}, {'id': 'constante:_ANCORA_REGISTRO_APROVADA', 'escopo': 'registro', 'tokens': ['_ANCORA_REGISTRO_APROVADA'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 1, 'hash': 'f54b286622b59638afc248a1f187e0ed6dfbdee1a69e16a2def60bdc561d7ad6', 'constante': '_ANCORA_REGISTRO_APROVADA'}, {'id': 'constante:_APELIDOS_COLADOS_EMAIL', 'escopo': 'identidade', 'tokens': ['_APELIDOS_COLADOS_EMAIL'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia identidade.', 'contagem': 61, 'hash': '4bd4ff583ad77c9e28d9e5eed82c9268a8492179ebdacbdd9d455c6ee9eb2fcb', 'constante': '_APELIDOS_COLADOS_EMAIL'}, {'id': 'constante:_APELIDOS_PESSOA', 'escopo': 'identidade', 'tokens': ['_APELIDOS_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia identidade.', 'contagem': 280, 'hash': '046e95b20ea064088ad521aa8bc6489ed576d0f7d6a7078d61892f5ff0b5aaa8', 'constante': '_APELIDOS_PESSOA'}, {'id': 'constante:_BASES_TIPO_ROTINA_BENIGNAS', 'escopo': 'wake', 'tokens': ['_BASES_TIPO_ROTINA_BENIGNAS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 111, 'hash': 'caa6e5d25d5211aec2d6ea0b9624ed2f1c2951ddad8d7c335611f6c5af671493', 'constante': '_BASES_TIPO_ROTINA_BENIGNAS'}, {'id': 'constante:_BASES_VOLTA15', 'escopo': 'wake', 'tokens': ['_BASES_VOLTA15'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 73, 'hash': '205404a240e16f8f8452e59dadfceb9096635a77b64c684328e6d41ee08bae45', 'constante': '_BASES_VOLTA15'}, {'id': 'constante:_BASES_VOLTA17', 'escopo': 'wake', 'tokens': ['_BASES_VOLTA17'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 17, 'hash': 'dbd775a2aab8b5618142c5e70a6bc43a1f87ce17bba1564d26eee226ebe36621', 'constante': '_BASES_VOLTA17'}, {'id': 'constante:_BASES_VOLTA18', 'escopo': 'wake', 'tokens': ['_BASES_VOLTA18'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 17, 'hash': '1c97d4199202986ff6db48159d832aac23eed318671a50def449ad81db6aef4f', 'constante': '_BASES_VOLTA18'}, {'id': 'constante:_BASES_VOLTA19', 'escopo': 'wake', 'tokens': ['_BASES_VOLTA19'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 15, 'hash': 'f1355b2a4eaec10e5802c37bb10f031ceab5ea9435b8489fa9e3178132dadab7', 'constante': '_BASES_VOLTA19'}, {'id': 'constante:_CABECAS_REGISTRO_PESSOA', 'escopo': 'identidade', 'tokens': ['_CABECAS_REGISTRO_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 30, 'hash': 'b214a1bcfa3c33d92306e1731df05a9c1a70e73240c63f3ec941dc47a3760d36', 'constante': '_CABECAS_REGISTRO_PESSOA'}, {'id': 'constante:_CABECAS_SISTEMA_NOMEADO', 'escopo': 'fontes', 'tokens': ['_CABECAS_SISTEMA_NOMEADO'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 17, 'hash': 'eea4520b7b10f119b1049745b0a6e8ac881e30ebf84e3dab3cdce5183d5614bc', 'constante': '_CABECAS_SISTEMA_NOMEADO'}, {'id': 'constante:_CABECAS_VINCULO_FONTE', 'escopo': 'fontes', 'tokens': ['_CABECAS_VINCULO_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 48, 'hash': '20113d81efee4275b78c188b70d6157b648b7d497170c3d50da397ec70e6b822', 'constante': '_CABECAS_VINCULO_FONTE'}, {'id': 'constante:_CAMPOS_ENTRADA_REGISTRO', 'escopo': 'identidade', 'tokens': ['_CAMPOS_ENTRADA_REGISTRO'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia identidade.', 'contagem': 16, 'hash': '17b34282a973c653ff7cdd250534c9d985e6377d7f20f9304067a42c2fa826da', 'constante': '_CAMPOS_ENTRADA_REGISTRO'}, {'id': 'constante:_CAMPOS_IDENTIDADE_PESSOA', 'escopo': 'identidade', 'tokens': ['_CAMPOS_IDENTIDADE_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia identidade.', 'contagem': 23, 'hash': 'a78e7a02d557516a1478b2d88bceca041009c117e1d7c19ed1df79aef2ff8da2', 'constante': '_CAMPOS_IDENTIDADE_PESSOA'}, {'id': 'constante:_CAMPOS_REGISTRO_LOCAL', 'escopo': 'identidade', 'tokens': ['_CAMPOS_REGISTRO_LOCAL'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia identidade.', 'contagem': 11, 'hash': 'f966788f804982cca18b58e5d00da5b6042f93e830ea8f6c333e0ba4ca87498f', 'constante': '_CAMPOS_REGISTRO_LOCAL'}, {'id': 'constante:_CHAVES_BENIGNAS_WAKE', 'escopo': 'wake', 'tokens': ['_CHAVES_BENIGNAS_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 66, 'hash': '73d8ed4b37c485e3bc9de6a11d9313b075307757b5a850c05db49df280b34aed', 'constante': '_CHAVES_BENIGNAS_WAKE'}, {'id': 'constante:_CHAVES_CONTEXTO_BENIGNO', 'escopo': 'wake', 'tokens': ['_CHAVES_CONTEXTO_BENIGNO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 64, 'hash': '030a5278362e3888c12f04613a048d60d8bfabee4a230fb9da23115e2f43e913', 'constante': '_CHAVES_CONTEXTO_BENIGNO'}, {'id': 'constante:_CHAVES_DIMENSAO_WAKE', 'escopo': 'wake', 'tokens': ['_CHAVES_DIMENSAO_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 10, 'hash': '7f933738395534ebabac6745bab53e8017f60afc7a88fbb4500f5641e7da7895', 'constante': '_CHAVES_DIMENSAO_WAKE'}, {'id': 'constante:_CHAVES_ESTADO_BENIGNO_WAKE', 'escopo': 'wake+contorno+gerado', 'tokens': ['_CHAVES_ESTADO_BENIGNO_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 18, 'hash': '5fcc505436dc90029719f6048a083e2ba52521cf7e9000ac456dfcb5e845c178', 'constante': '_CHAVES_ESTADO_BENIGNO_WAKE'}, {'id': 'constante:_CHAVES_GRAVE_WAKE', 'escopo': 'wake', 'tokens': ['_CHAVES_GRAVE_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 37, 'hash': '275dbd87746e68d081287c9015620dddf01c06faa49059da8a2b61f52c0077c5', 'constante': '_CHAVES_GRAVE_WAKE'}, {'id': 'constante:_CHAVES_NEGACAO_BENIGNA', 'escopo': 'wake', 'tokens': ['_CHAVES_NEGACAO_BENIGNA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 10, 'hash': '2b0774587a3f5c90478dc265119d738ef381499f194d58e6596fa37dedd18506', 'constante': '_CHAVES_NEGACAO_BENIGNA'}, {'id': 'constante:_CHAVES_NEGATIVO_GRAVE', 'escopo': 'wake', 'tokens': ['_CHAVES_NEGATIVO_GRAVE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 23, 'hash': 'd0ff9f79d44267430d7109a45d6b6368c5bd660406c91022c981b8795a233d17', 'constante': '_CHAVES_NEGATIVO_GRAVE'}, {'id': 'constante:_CHAVES_NEUTRO_PROVADO', 'escopo': 'wake+contorno+gerado', 'tokens': ['_CHAVES_NEUTRO_PROVADO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 21, 'hash': '79aa9b5f5dcdc44f4d188069ef3a316ed3a049a8d97d1c0379276504b0686a4f', 'constante': '_CHAVES_NEUTRO_PROVADO'}, {'id': 'constante:_CHAVES_VALOR_GRAVE_WAKE', 'escopo': 'wake', 'tokens': ['_CHAVES_VALOR_GRAVE_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 9, 'hash': '33c97a3aca006f00d3fdaf13ca7b355ab766c11b700adb202bfaf492c5579f02', 'constante': '_CHAVES_VALOR_GRAVE_WAKE'}, {'id': 'constante:_CLASSIFICACAO_CLASSES', 'escopo': 'registro', 'tokens': ['_CLASSIFICACAO_CLASSES'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 24, 'hash': '918c4dfd7a9a179f7b0b77c3057a9c3893eb37af2e5162c7baa1705d27589df8', 'constante': '_CLASSIFICACAO_CLASSES'}, {'id': 'constante:_CLASSIFICACAO_CONSTANTES', 'escopo': 'registro', 'tokens': ['_CLASSIFICACAO_CONSTANTES'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 864, 'hash': 'fe8a8b533d3833e97e5a16cce3dce721ccdf62eb2db89cb69ca03431b1540414', 'constante': '_CLASSIFICACAO_CONSTANTES'}, {'id': 'constante:_CLASSIFICACAO_FUNCOES', 'escopo': 'registro', 'tokens': ['_CLASSIFICACAO_FUNCOES'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 408, 'hash': '4982a7d54232a110f92aadc4a9b07221ca2193ca7c561dfbfac0244e59396e24', 'constante': '_CLASSIFICACAO_FUNCOES'}, {'id': 'constante:_CONCEITOS_GRAVE', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_CONCEITOS_GRAVE'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 502, 'hash': '484fa4640bbde4d9df75d8a6720056ff3dac9459065714ba4b20a97d4d15fa0a', 'constante': '_CONCEITOS_GRAVE'}, {'id': 'constante:_DOMINIOS_EXATOS_FONTE', 'escopo': 'fontes', 'tokens': ['_DOMINIOS_EXATOS_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 98, 'hash': 'f5952f2fab2ec3ba3da0e93b3aa9ab9c2e153a0d56d8b61b223c5743b361a15e', 'constante': '_DOMINIOS_EXATOS_FONTE'}, {'id': 'constante:_DOMINIOS_FAMILIA_FONTE', 'escopo': 'fontes', 'tokens': ['_DOMINIOS_FAMILIA_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 234, 'hash': '2e19d22a6163d314b5ee18a3aeccac09f9fc0d7cf3ea876d82a9177d9f752e44', 'constante': '_DOMINIOS_FAMILIA_FONTE'}, {'id': 'constante:_DOMINIOS_FONTE_PROVADOS', 'escopo': 'fontes', 'tokens': ['_DOMINIOS_FONTE_PROVADOS'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 6, 'hash': '3cbeabb5c875de9a5784a2cde8cd6d319541ea5c4c46720870ef645166bb5b98', 'constante': '_DOMINIOS_FONTE_PROVADOS'}, {'id': 'constante:_ENCHIMENTO_CONTORNO', 'escopo': 'contorno', 'tokens': ['_ENCHIMENTO_CONTORNO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 23, 'hash': '3eb7e41d10a94860daddc1d5bfc08b1ef4cb93ac7ab4ff22288ca8ac89daa785', 'constante': '_ENCHIMENTO_CONTORNO'}, {'id': 'constante:_ENTIDADES_FONTE', 'escopo': 'fontes', 'tokens': ['_ENTIDADES_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 18, 'hash': 'e9bddc54b32fb293af69a9911c8839c68a70283d1852c65469e623833479eec4', 'constante': '_ENTIDADES_FONTE'}, {'id': 'constante:_ENTIDADE_FAMILIA_FONTE', 'escopo': 'fontes', 'tokens': ['_ENTIDADE_FAMILIA_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 554, 'hash': '4b767fdf1b840ac61dd4160e4468b785b4ddf7b203b0fa7e10f60428dbebc3ff', 'constante': '_ENTIDADE_FAMILIA_FONTE'}, {'id': 'constante:_ENTIDADE_FRASE_FONTE', 'escopo': 'fontes', 'tokens': ['_ENTIDADE_FRASE_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 448, 'hash': 'fd4e847923ade9cd45152f12d282e8ba5799a0f48de1e86104e2b0c6b3091503', 'constante': '_ENTIDADE_FRASE_FONTE'}, {'id': 'constante:_EXATOS_SENSIVEIS', 'escopo': 'autocriacao', 'tokens': ['_EXATOS_SENSIVEIS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 26, 'hash': '1262c45aa3964c679bba9582d7bfb10354ecddb1479df24cf1105bd637335313', 'constante': '_EXATOS_SENSIVEIS'}, {'id': 'constante:_FONTES_VOLTA15', 'escopo': 'fontes', 'tokens': ['_FONTES_VOLTA15'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 59, 'hash': '70a598445bfa734f5f5ef595cd4d1ed5a3eca29aae427ebdbc784e58a25e2c44', 'constante': '_FONTES_VOLTA15'}, {'id': 'constante:_FONTES_VOLTA16', 'escopo': 'fontes', 'tokens': ['_FONTES_VOLTA16'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 17, 'hash': '38cbcfc278cee6b3a22d93e3614b29a8a98d0e7c5da686895506ca2b79cdca5c', 'constante': '_FONTES_VOLTA16'}, {'id': 'constante:_FONTES_VOLTA17', 'escopo': 'fontes', 'tokens': ['_FONTES_VOLTA17'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 11, 'hash': 'd35e120edcbc7377c37f062cc8d3650b1bf0c7227b0236609dc018cd83f1bb56', 'constante': '_FONTES_VOLTA17'}, {'id': 'constante:_FONTES_VOLTA18', 'escopo': 'fontes', 'tokens': ['_FONTES_VOLTA18'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 7, 'hash': '493eadbe946d83daa7cf9e7673e7ae8106ef9bfb28879c3ff8d4f2500fc2def8', 'constante': '_FONTES_VOLTA18'}, {'id': 'constante:_FONTES_VOLTA19', 'escopo': 'fontes', 'tokens': ['_FONTES_VOLTA19'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 20, 'hash': 'bfc94d5cc824d7d4a6fe0cead46e6ed60fe46b8a14ba76bf84cede04213b8d29', 'constante': '_FONTES_VOLTA19'}, {'id': 'constante:_FORMAS_VERBO_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_FORMAS_VERBO_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 15, 'hash': '7fe7ceb09f9824177ad6901fb54c8fa0f429798138c93d2fdcf5cdc7c707aa7e', 'constante': '_FORMAS_VERBO_IMPACTO'}, {'id': 'constante:_FRASES_CONSULTA_CNPJ', 'escopo': 'fontes', 'tokens': ['_FRASES_CONSULTA_CNPJ'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 7, 'hash': '2db8dc2cf8c32c78a72507178792f31fa7ebb002006123c16f4d6902f9e63e7c', 'constante': '_FRASES_CONSULTA_CNPJ'}, {'id': 'constante:_FRASES_FONTE_PROVADAS', 'escopo': 'fontes', 'tokens': ['_FRASES_FONTE_PROVADAS'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 228, 'hash': '67e2a8d16ed3460074a97a2521ab5bc98849111d486a9f14dfd9c3426a24967e', 'constante': '_FRASES_FONTE_PROVADAS'}, {'id': 'constante:_FRASES_MOTIVO_APROVACAO', 'escopo': 'identidade', 'tokens': ['_FRASES_MOTIVO_APROVACAO'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 33, 'hash': '026374668fcff00b9dfb1e22ef64cc068a78d0c4339c47e5fa42ac832ac1b762', 'constante': '_FRASES_MOTIVO_APROVACAO'}, {'id': 'constante:_FRASES_REGISTRO_APROVACAO', 'escopo': 'identidade', 'tokens': ['_FRASES_REGISTRO_APROVACAO'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 39, 'hash': 'da78089b05e634437ef8a187be1daf7b621d881cff56962839d5ee961cad643e', 'constante': '_FRASES_REGISTRO_APROVACAO'}, {'id': 'constante:_FRASES_REGISTRO_PESSOA', 'escopo': 'identidade', 'tokens': ['_FRASES_REGISTRO_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 39, 'hash': '915f8365e3dca604c425323fbd006028deae83c68d3053530c1597fcd4f6c109', 'constante': '_FRASES_REGISTRO_PESSOA'}, {'id': 'constante:_GENERICO_FONTE', 'escopo': 'fontes', 'tokens': ['_GENERICO_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia fontes.', 'contagem': 174, 'hash': 'ad239f782ea884edb9bd422590f18bebfd377bd2c48dc2f242a88f17fc531d7c', 'constante': '_GENERICO_FONTE'}, {'id': 'constante:_GUARDAS_CONCEITO_GRAVE', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_GUARDAS_CONCEITO_GRAVE'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 82, 'hash': '64041078a26f435931d07d9de2e3009b58f6329d0546a054577c9a350ffa6298', 'constante': '_GUARDAS_CONCEITO_GRAVE'}, {'id': 'constante:_GUARDAS_CONCEITO_POR_ESCOPO', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_GUARDAS_CONCEITO_POR_ESCOPO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 24, 'hash': '1f989edb52f81d7f1c28768a4cf202c84527d2a1e74e8fd440edb10a70eb0fe1', 'constante': '_GUARDAS_CONCEITO_POR_ESCOPO'}, {'id': 'constante:_IDIOMAS_CODIGOS', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_CODIGOS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 187, 'hash': '7ddc9d0f366041aee9aa8e314ca098652227466591780f0b5a64bb92c2d6f227', 'constante': '_IDIOMAS_CODIGOS'}, {'id': 'constante:_IDIOMAS_CODIGOS_3', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_CODIGOS_3'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 143, 'hash': '1b7edb0ef1bf7a62fe3bf1f6aaaf577cf79b7dd6eca6b0b4f0ad400d22e23333', 'constante': '_IDIOMAS_CODIGOS_3'}, {'id': 'constante:_IDIOMAS_EXTLANG', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_EXTLANG'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 510, 'hash': '0e6265b927a681709f4753c108e2fe23ad08036d16889bd5a426fde604030fc2', 'constante': '_IDIOMAS_EXTLANG'}, {'id': 'constante:_IDIOMAS_GRANDFATHERED', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_GRANDFATHERED'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 30, 'hash': '8ed0333e17aa8fed988462bde5a6bd09ac71b6a5bd48c78b5ffdd39272fc3a93', 'constante': '_IDIOMAS_GRANDFATHERED'}, {'id': 'constante:_IDIOMAS_ISO', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_ISO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 24, 'hash': '9e71fae371c607cac4c87148f7e8468eed01e29ecf26b11c845951fdf17865ef', 'constante': '_IDIOMAS_ISO'}, {'id': 'constante:_IDIOMAS_NOMES', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_NOMES'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 429, 'hash': '2c88c2cca3e58b80ac099c40cb2fd113cbf9dd9147d50434d758934407a89c78', 'constante': '_IDIOMAS_NOMES'}, {'id': 'constante:_IDIOMAS_REGIOES', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_REGIOES'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 10, 'hash': 'a9cdfb6aa89dffe3bae6436d40188bf41866dfa1d5cca479f8bc53d9a24c39d4', 'constante': '_IDIOMAS_REGIOES'}, {'id': 'constante:_IDIOMAS_SCRIPTS', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_SCRIPTS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 10, 'hash': '788793e2eb059cd45ff10917d2089e95841b4c9fc4eebb6007aeb8e0f7e81a8d', 'constante': '_IDIOMAS_SCRIPTS'}, {'id': 'constante:_IDIOMAS_VARIANTES', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_VARIANTES'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 10, 'hash': '459cf5ca468cf6920d6742e12eb1253ab2a226e872171b8c3cfc76c4ff1d9b33', 'constante': '_IDIOMAS_VARIANTES'}, {'id': 'constante:_IDIOMAS_VARIANTES_PREFIXOS', 'escopo': 'wake+contorno+gerado', 'tokens': ['_IDIOMAS_VARIANTES_PREFIXOS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 607, 'hash': 'b7b01d67f749a24ea2021ceb8214fcc042182894b2753eadb4ebd4e85e747563', 'constante': '_IDIOMAS_VARIANTES_PREFIXOS'}, {'id': 'constante:_IDIOMAS_VOLTA15', 'escopo': 'wake', 'tokens': ['_IDIOMAS_VOLTA15'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 32, 'hash': 'b988cebea517ed2401283fa5f5baad8d7a97495af9595eb73d563f35cb415684', 'constante': '_IDIOMAS_VOLTA15'}, {'id': 'constante:_IDIOMAS_VOLTA16', 'escopo': 'wake', 'tokens': ['_IDIOMAS_VOLTA16'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 8, 'hash': 'fe8f71670d8d4b2d8a79e284ba2032568c42855ae3fbf61b61ba0ba58e148416', 'constante': '_IDIOMAS_VOLTA16'}, {'id': 'constante:_IDIOMAS_VOLTA17', 'escopo': 'wake', 'tokens': ['_IDIOMAS_VOLTA17'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 23, 'hash': '59ea05f2f26be2a3df48ba9e293ebf2435a0f1d490153fe18105d44a83751850', 'constante': '_IDIOMAS_VOLTA17'}, {'id': 'constante:_IDIOMAS_VOLTA18', 'escopo': 'wake', 'tokens': ['_IDIOMAS_VOLTA18'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 13, 'hash': '82247b6a4a78e99c0156acd833290fd292f2d3d1604dc7bd2ed0061e2c436ced', 'constante': '_IDIOMAS_VOLTA18'}, {'id': 'constante:_IDIOMAS_VOLTA19', 'escopo': 'wake', 'tokens': ['_IDIOMAS_VOLTA19'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia wake.', 'contagem': 9, 'hash': 'b9c1e4806de94817501bca50355a9e39c224e4302419fee48c586cacdeafb676', 'constante': '_IDIOMAS_VOLTA19'}, {'id': 'constante:_IMPACTOS_VOLTA16', 'escopo': 'autocriacao', 'tokens': ['_IMPACTOS_VOLTA16'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 17, 'hash': '1d543a5995215ce62efdfe1feb27c075fb91badc9e058ced86ef0ce4285d8ad1', 'constante': '_IMPACTOS_VOLTA16'}, {'id': 'constante:_IMPACTOS_VOLTA17', 'escopo': 'autocriacao', 'tokens': ['_IMPACTOS_VOLTA17'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 29, 'hash': 'cb4d6eabf5a0fa8b4e22b8f2fce1be37825c2f0da2d46e82d7cc0ca5d9b72b51', 'constante': '_IMPACTOS_VOLTA17'}, {'id': 'constante:_IMPACTOS_VOLTA18', 'escopo': 'autocriacao', 'tokens': ['_IMPACTOS_VOLTA18'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 47, 'hash': '6826fdf1a20f768f1d5e5ebd51956ce4f2f49a6b7b9fffa7616425ec089c5646', 'constante': '_IMPACTOS_VOLTA18'}, {'id': 'constante:_IMPACTOS_VOLTA19', 'escopo': 'autocriacao', 'tokens': ['_IMPACTOS_VOLTA19'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 43, 'hash': 'e2855c2f624ee1233b8ac06c76e9df97291ce1693679f086dc54dfad82741778', 'constante': '_IMPACTOS_VOLTA19'}, {'id': 'constante:_MARCADORES_EXTERNOS_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_MARCADORES_EXTERNOS_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 8, 'hash': 'c3e9e26e3eececf00a612748fe7b8e33e5a5f344a94a7b2fca6ebe943ac9c7b3', 'constante': '_MARCADORES_EXTERNOS_IMPACTO'}, {'id': 'constante:_MARCADORES_FALSO_IDIOMA', 'escopo': 'wake', 'tokens': ['_MARCADORES_FALSO_IDIOMA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 16, 'hash': '9e8961a6a7a1ad102eab4d087a04c871be48e8792dd0b33e62a6818f3feab74f', 'constante': '_MARCADORES_FALSO_IDIOMA'}, {'id': 'constante:_MODIFICADORES_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_MODIFICADORES_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 22, 'hash': '7fd65f17c357b1715941b9b5bd1331f91ed688a914493513bd383ab1d67cd2f4', 'constante': '_MODIFICADORES_IMPACTO'}, {'id': 'constante:_MOTIVOS_CLASSIFICACAO', 'escopo': 'registro', 'tokens': ['_MOTIVOS_CLASSIFICACAO'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 16, 'hash': 'f2ea7c8d38413497020f52b057d1b19a14ad0dbaf5e83e4c0055dbd4cb8fe964', 'constante': '_MOTIVOS_CLASSIFICACAO'}, {'id': 'constante:_NAO_SEGMENTAR_FONTE', 'escopo': 'fontes', 'tokens': ['_NAO_SEGMENTAR_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia fontes.', 'contagem': 8, 'hash': '39dc66082cdbdacd7fab0c7432bb944e593cb0eb4bf0c5d1f4319024a457ba7d', 'constante': '_NAO_SEGMENTAR_FONTE'}, {'id': 'constante:_NAO_SENSIVEL_EXATO', 'escopo': 'autocriacao+contorno+gerado', 'tokens': ['_NAO_SENSIVEL_EXATO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+contorno+gerado.', 'contagem': 7, 'hash': 'd56859de126184d5ef6bd5af38bf54deeab9465b1ec2da7cd5ca44d0384d4559', 'constante': '_NAO_SENSIVEL_EXATO'}, {'id': 'constante:_NAO_SENSIVEL_PREFIXO', 'escopo': 'autocriacao+contorno+gerado', 'tokens': ['_NAO_SENSIVEL_PREFIXO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+contorno+gerado.', 'contagem': 33, 'hash': '41ee28ca462f42c9987167df3b8f0cb2b0f3593cd7e89f5a3d335bb81bc2de22', 'constante': '_NAO_SENSIVEL_PREFIXO'}, {'id': 'constante:_NEGADORES_PLANTAO', 'escopo': 'plantao', 'tokens': ['_NEGADORES_PLANTAO'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia plantao.', 'contagem': 40, 'hash': 'cb4426f73de2ee721a3d8ad3aecdf3d63de4a4d20bd4e4a1c6e247b579dcc4f9', 'constante': '_NEGADORES_PLANTAO'}, {'id': 'constante:_NEGADORES_STATUS', 'escopo': 'wake', 'tokens': ['_NEGADORES_STATUS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 14, 'hash': '13d12a77563c989211e29fe6fc5922e69e6be1b8f2be566b9fbf5b46d20e1c9e', 'constante': '_NEGADORES_STATUS'}, {'id': 'constante:_OBJETOS_EQUIPE_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_OBJETOS_EQUIPE_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 54, 'hash': '9bbaf0ed2b5701ad011b62d0139233bfb9c10eebfe275a002a1185eb364fe77e', 'constante': '_OBJETOS_EQUIPE_IMPACTO'}, {'id': 'constante:_OBJETOS_FRONTEIRA_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_OBJETOS_FRONTEIRA_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 75, 'hash': '9410a5503775342d87be617cea46601cb4b4548afbf5fd56583565a91e8c754c', 'constante': '_OBJETOS_FRONTEIRA_IMPACTO'}, {'id': 'constante:_OBJETOS_INTERNOS_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_OBJETOS_INTERNOS_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 57, 'hash': '6b6cc7c4f3a76227d5476264d0b2163880998e92ed38abf3cc56707809b736ba', 'constante': '_OBJETOS_INTERNOS_IMPACTO'}, {'id': 'constante:_OBJETOS_VOLTA15', 'escopo': 'autocriacao', 'tokens': ['_OBJETOS_VOLTA15'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 44, 'hash': '14a3342eca3c91a78b6cdf50bf49f2a97d156ee06dfd61222a735df6bafba41a', 'constante': '_OBJETOS_VOLTA15'}, {'id': 'constante:_ORGAOS_FONTE', 'escopo': 'fontes', 'tokens': ['_ORGAOS_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 26, 'hash': '51ae7934ea8217c38f30f5547bcfefa7c19f6844ddeaf93f31489bfe6cb6ac63', 'constante': '_ORGAOS_FONTE'}, {'id': 'constante:_PAPEIS_PESSOA', 'escopo': 'identidade', 'tokens': ['_PAPEIS_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia identidade.', 'contagem': 35, 'hash': '8402322e88ce2ea358d7399268394d0a49c21e9994bf620a97f7f2186524a943', 'constante': '_PAPEIS_PESSOA'}, {'id': 'constante:_PARADAS_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_PARADAS_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 32, 'hash': 'a8fba12369a93e8b5f7d0887f03009eab6297cb6b7cedc1cc66e2fdf6b096158', 'constante': '_PARADAS_IMPACTO'}, {'id': 'constante:_PARES_DESTRUTIVOS_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_PARES_DESTRUTIVOS_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 90, 'hash': '2e04d491145ec0d5866b65b2de5481d03ac18c386e40594785bf6b6cc6983da2', 'constante': '_PARES_DESTRUTIVOS_IMPACTO'}, {'id': 'constante:_PARES_MUTACAO_FRONTEIRA_PROVADOS', 'escopo': 'autocriacao+gerado', 'tokens': ['_PARES_MUTACAO_FRONTEIRA_PROVADOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+gerado.', 'contagem': 60, 'hash': '5ac34160819ddd293482881d4106ecf3925f1e3d583331c0e9638e4d19f4a2ae', 'constante': '_PARES_MUTACAO_FRONTEIRA_PROVADOS'}, {'id': 'constante:_PARES_SOBRENOMES_COMPLETOS_DISTINTOS', 'escopo': 'identidade+gerado', 'tokens': ['_PARES_SOBRENOMES_COMPLETOS_DISTINTOS'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade+gerado.', 'contagem': 16, 'hash': '01156e2525c8ea3b0c47b3b7c2f3c40397659327744d875905f78814da86d74f', 'constante': '_PARES_SOBRENOMES_COMPLETOS_DISTINTOS'}, {'id': 'constante:_PREFIXOS_GUARDA_CONCEITO', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_PREFIXOS_GUARDA_CONCEITO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 43, 'hash': '7af272ca4e4199e29156bd66a5603925b9a73dde5c33f7606956ae000cdcdaaa', 'constante': '_PREFIXOS_GUARDA_CONCEITO'}, {'id': 'constante:_PREPOSICOES_FONTE', 'escopo': 'fontes', 'tokens': ['_PREPOSICOES_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 21, 'hash': 'c8273fcfcaf714b2224b0a2cedeaaadf35a38513f8950dec3a7a4695104cea23', 'constante': '_PREPOSICOES_FONTE'}, {'id': 'constante:_QUALIFICADORES_FONTE', 'escopo': 'fontes', 'tokens': ['_QUALIFICADORES_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 26, 'hash': '4aa8fe8b94068a6c8197022f5e4eb4b3cd30abdba5d38958f8e82b3459ad64d6', 'constante': '_QUALIFICADORES_FONTE'}, {'id': 'constante:_QUALIFICADORES_GENERICOS_FONTE', 'escopo': 'fontes', 'tokens': ['_QUALIFICADORES_GENERICOS_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia fontes.', 'contagem': 23, 'hash': '58833c7ce5652d96cba0fd2c8e15a99537ee73fb88b568760bc10968ef862bfa', 'constante': '_QUALIFICADORES_GENERICOS_FONTE'}, {'id': 'constante:_QUALIFICADORES_IDIOMA', 'escopo': 'wake+contorno+gerado', 'tokens': ['_QUALIFICADORES_IDIOMA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 219, 'hash': '8198dc450814670ece250c54b3afdbe934af9d76626f2d38491768abeb4c5924', 'constante': '_QUALIFICADORES_IDIOMA'}, {'id': 'constante:_QUALIFICADORES_PROIBIDOS_FONTE', 'escopo': 'fontes', 'tokens': ['_QUALIFICADORES_PROIBIDOS_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia fontes.', 'contagem': 40, 'hash': '0b197d85ec7a69b3e4eb309598dec5737e5ca78d13d450099abee2d44c7fef0e', 'constante': '_QUALIFICADORES_PROIBIDOS_FONTE'}, {'id': 'constante:_RADICAIS_PROIBIDOS_IMPACTO_INTERNO', 'escopo': 'autocriacao', 'tokens': ['_RADICAIS_PROIBIDOS_IMPACTO_INTERNO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 7, 'hash': '876a41508f78e91c83fe277a7a34bdb187008ebbc1796267fd3db05105a54997', 'constante': '_RADICAIS_PROIBIDOS_IMPACTO_INTERNO'}, {'id': 'constante:_RADICAIS_SENSIVEIS', 'escopo': 'autocriacao', 'tokens': ['_RADICAIS_SENSIVEIS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 46, 'hash': '4928565f447c0166f2377f5ca50b75fa7637c0f9e4e813ffd9980213471ab74f', 'constante': '_RADICAIS_SENSIVEIS'}, {'id': 'constante:_REGIOES_BR_FRASES', 'escopo': 'wake+contorno+gerado', 'tokens': ['_REGIOES_BR_FRASES'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 90, 'hash': '7c27eee28139ea8fd5594d007d058368b3d74308d8a3990a6da151c3ff81d277', 'constante': '_REGIOES_BR_FRASES'}, {'id': 'constante:_REGISTRO_FALHA_FECHADA', 'escopo': 'registro', 'tokens': ['_REGISTRO_FALHA_FECHADA'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 4, 'hash': 'e9333e602d26acc29dbaeb739697876545ddc5f54cdffbbf786c67147a681551', 'constante': '_REGISTRO_FALHA_FECHADA'}, {'id': 'constante:_ROTULOS_FRONTEIRA_PROVADOS', 'escopo': 'autocriacao+gerado', 'tokens': ['_ROTULOS_FRONTEIRA_PROVADOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+gerado.', 'contagem': 28, 'hash': '96035e2e552daec7618344cf113f348ccdd0b7a1d4640fbfe9e19a5fa9412a17', 'constante': '_ROTULOS_FRONTEIRA_PROVADOS'}, {'id': 'constante:_SEGUNDO_NIVEL', 'escopo': 'fontes', 'tokens': ['_SEGUNDO_NIVEL'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 16, 'hash': '81abec8918626bd79ac339726616cf158bfb83581b509a4d7adde73b5dbbc482', 'constante': '_SEGUNDO_NIVEL'}, {'id': 'constante:_SINGLETONS_FONTE_PROVADOS', 'escopo': 'fontes', 'tokens': ['_SINGLETONS_FONTE_PROVADOS'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 5, 'hash': 'e65f24bfd8399b00c4d62c6f76b587f16c0e23781599fad7a7a889970b7fdb64', 'constante': '_SINGLETONS_FONTE_PROVADOS'}, {'id': 'constante:_SINONIMOS_TOKEN', 'escopo': 'autocriacao+plantao+wake+contorno+fontes+gerado', 'tokens': ['_SINONIMOS_TOKEN'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+fontes+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia autocriacao+plantao+wake+contorno+fontes+gerado.', 'contagem': 152, 'hash': '9b0f45e4afecea2dd273ad28bb36e063e460177a966fb7451827ae7b8b80ae59', 'constante': '_SINONIMOS_TOKEN'}, {'id': 'constante:_SISTEMAS_FONTE_CONHECIDOS', 'escopo': 'fontes', 'tokens': ['_SISTEMAS_FONTE_CONHECIDOS'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 11, 'hash': 'd24ed2aa3ebfdd4df27aae427b3fb8c3c23470bbbc83832fd6912301b46fdd40', 'constante': '_SISTEMAS_FONTE_CONHECIDOS'}, {'id': 'constante:_SISTEMAS_REGISTRO_PESSOA', 'escopo': 'identidade', 'tokens': ['_SISTEMAS_REGISTRO_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade.', 'contagem': 21, 'hash': '325645a21fad377486a8dc4e1604c68f68b96e3bc4bf97363a24a472695cc87b', 'constante': '_SISTEMAS_REGISTRO_PESSOA'}, {'id': 'constante:_SOBRENOMES_COMPLETOS', 'escopo': 'identidade+gerado', 'tokens': ['_SOBRENOMES_COMPLETOS'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade+gerado.', 'contagem': 117, 'hash': '88ecc3ccfce4db2496cb66576bd5b65debe5e3f2f221c5767b841ddae991acda', 'constante': '_SOBRENOMES_COMPLETOS'}, {'id': 'constante:_SOBRENOMES_COMPLETOS_REGISTRO', 'escopo': 'identidade+gerado', 'tokens': ['_SOBRENOMES_COMPLETOS_REGISTRO'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade+gerado.', 'contagem': 1616, 'hash': '0cb8cc33219ea74fc3f5e09198c95261b8a543e606d0201f156bd9313fdd9bdf', 'constante': '_SOBRENOMES_COMPLETOS_REGISTRO'}, {'id': 'constante:_SUBSTANTIVOS_IMPACTO_LEGITIMO', 'escopo': 'autocriacao', 'tokens': ['_SUBSTANTIVOS_IMPACTO_LEGITIMO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 148, 'hash': '6966ebc4e45728e91392883cbe86cba1ed3ea4df98f495cb8a37b43fa8e41fc8', 'constante': '_SUBSTANTIVOS_IMPACTO_LEGITIMO'}, {'id': 'constante:_SUFIXOS_COMPOSTO', 'escopo': 'autocriacao', 'tokens': ['_SUFIXOS_COMPOSTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 69, 'hash': 'd96589e6a94c50768dcc425087003c5dae028d00be42f31114a9383ee939f278', 'constante': '_SUFIXOS_COMPOSTO'}, {'id': 'constante:_SUFIXOS_CONCEITO_GRAVE', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_SUFIXOS_CONCEITO_GRAVE'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 206, 'hash': '0d0f1e03106f7ad0f9b592b36e964d45e6b3bd2d1ea7060cec7050e34544a5b7', 'constante': '_SUFIXOS_CONCEITO_GRAVE'}, {'id': 'constante:_SUFIXOS_SOBRENOME_COMPLETO', 'escopo': 'identidade', 'tokens': ['_SUFIXOS_SOBRENOME_COMPLETO'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia identidade.', 'contagem': 117, 'hash': '77432d53ffb7e0e7e52db5587b404ff9e25c4d0a0a6c214238298b39055795b3', 'constante': '_SUFIXOS_SOBRENOME_COMPLETO'}, {'id': 'constante:_SUFIXOS_VERBO_DESTRUTIVO', 'escopo': 'autocriacao', 'tokens': ['_SUFIXOS_VERBO_DESTRUTIVO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 26, 'hash': '607646a7b63f7675de5ed41abbdc3e4c2ec5f7ccbd3a2ffbdb5a39d3d894e002', 'constante': '_SUFIXOS_VERBO_DESTRUTIVO'}, {'id': 'constante:_SUPERFICIES_FONTE', 'escopo': 'fontes', 'tokens': ['_SUPERFICIES_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 32, 'hash': '360b5b91aee818cf524296aa29f5efcfd0d51ce2a42dbfbafbd17953a445bdd9', 'constante': '_SUPERFICIES_FONTE'}, {'id': 'constante:_TESTE_FALHA_FECHADA', 'escopo': 'registro', 'tokens': ['_TESTE_FALHA_FECHADA'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 4, 'hash': '6281ae7c27ae707c88fcd058cbb8554cda665984925646c70f7a191c6efe5a78', 'constante': '_TESTE_FALHA_FECHADA'}, {'id': 'constante:_TIPOS_IMPORTANTES_WAKE', 'escopo': 'wake', 'tokens': ['_TIPOS_IMPORTANTES_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 9, 'hash': '2631613110394775dc822c138a7c57a0b6212f26af3edc35b35e58b81c4e41cf', 'constante': '_TIPOS_IMPORTANTES_WAKE'}, {'id': 'constante:_TITULOS_PESSOA', 'escopo': 'identidade', 'tokens': ['_TITULOS_PESSOA'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia identidade.', 'contagem': 23, 'hash': 'a5ecc4563589b6b687b8f30b268c999e1b3ae0f23b8e48ffb9e34ad3a70363d4', 'constante': '_TITULOS_PESSOA'}, {'id': 'constante:_TLD_SOLTO', 'escopo': 'fontes', 'tokens': ['_TLD_SOLTO'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia fontes.', 'contagem': 14, 'hash': 'c5cb1571a1a6b83bcf25afacfe8dbc6fc3a38949276cc75c988cb78d31d4a494', 'constante': '_TLD_SOLTO'}, {'id': 'constante:_TOKENS_AUSENCIA_GRAVE', 'escopo': 'wake', 'tokens': ['_TOKENS_AUSENCIA_GRAVE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 43, 'hash': '703eebe9b05e9c5017c6949d899b3bc063233dcdd389a80c154413b68631d6d7', 'constante': '_TOKENS_AUSENCIA_GRAVE'}, {'id': 'constante:_TOKENS_BAIXA_PLANTAO', 'escopo': 'plantao', 'tokens': ['_TOKENS_BAIXA_PLANTAO'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia plantao.', 'contagem': 302, 'hash': '033401cb7dbf2686f5497d7caeef8b7cb4213ebc59ffeff1f0a3f6202123f5fd', 'constante': '_TOKENS_BAIXA_PLANTAO'}, {'id': 'constante:_TOKENS_BENIGNOS_WAKE', 'escopo': 'wake', 'tokens': ['_TOKENS_BENIGNOS_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 190, 'hash': 'ccc7d5d731ed8cb987a8369bc4655a0c1750208856abc6da10f779b4ae85a19a', 'constante': '_TOKENS_BENIGNOS_WAKE'}, {'id': 'constante:_TOKENS_CHAVE_GRAVE_WAKE', 'escopo': 'wake', 'tokens': ['_TOKENS_CHAVE_GRAVE_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 31, 'hash': 'b535fe7b8cbb5edba86d40bd9e433e9aa1e2a3422d4fa975a32354ed524c1a9c', 'constante': '_TOKENS_CHAVE_GRAVE_WAKE'}, {'id': 'constante:_TOKENS_CONTEXTO_BENIGNO', 'escopo': 'wake', 'tokens': ['_TOKENS_CONTEXTO_BENIGNO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 47, 'hash': '17c116523fb69a7a7a3a67029686b801fea1a6655ffc717fe8ad100a7d453a8e', 'constante': '_TOKENS_CONTEXTO_BENIGNO'}, {'id': 'constante:_TOKENS_CONTORNO_MEDIO', 'escopo': 'contorno', 'tokens': ['_TOKENS_CONTORNO_MEDIO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia contorno.', 'contagem': 79, 'hash': '3c178282f8cd068148726d3acdb3def51dc4f5eaa53b1debf590c41d756b34db', 'constante': '_TOKENS_CONTORNO_MEDIO'}, {'id': 'constante:_TOKENS_ESTADO_BENIGNO_NEGADO', 'escopo': 'wake', 'tokens': ['_TOKENS_ESTADO_BENIGNO_NEGADO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 44, 'hash': '324e6ec1889d2cf5b57c3f6926e268d9fc2bc90b30f17752193cc762959a7ea6', 'constante': '_TOKENS_ESTADO_BENIGNO_NEGADO'}, {'id': 'constante:_TOKENS_EXATOS_FONTE', 'escopo': 'fontes', 'tokens': ['_TOKENS_EXATOS_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 52, 'hash': 'd77fe8a0acce45294a053760a3b7b0da85136f1815225f18321094ecfdf8ccf7', 'constante': '_TOKENS_EXATOS_FONTE'}, {'id': 'constante:_TOKENS_FONTE_CONHECIDOS', 'escopo': 'fontes', 'tokens': ['_TOKENS_FONTE_CONHECIDOS'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 14, 'hash': '36590dcf0c66061536f191fb8b8832937596c2334772ddc5474d7ecaa8b41bbf', 'constante': '_TOKENS_FONTE_CONHECIDOS'}, {'id': 'constante:_TOKENS_GRAVE_IDIOMA', 'escopo': 'wake', 'tokens': ['_TOKENS_GRAVE_IDIOMA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 16, 'hash': '83078b69305adeeece685056c65f6c25fe11f6943f192ce793951a7d9d067c18', 'constante': '_TOKENS_GRAVE_IDIOMA'}, {'id': 'constante:_TOKENS_GRAVE_IDIOMA_CATEGORIAS', 'escopo': 'wake', 'tokens': ['_TOKENS_GRAVE_IDIOMA_CATEGORIAS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 252, 'hash': 'f9941227dad6f3940eace701cb9ff99098f9b9be8b22fcf59089b40990d252d1', 'constante': '_TOKENS_GRAVE_IDIOMA_CATEGORIAS'}, {'id': 'constante:_TOKENS_GRAVE_PLANTAO', 'escopo': 'plantao', 'tokens': ['_TOKENS_GRAVE_PLANTAO'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia plantao.', 'contagem': 76, 'hash': '36a4f16d062c6c47dcb9cee33b53b819f5127e3ee9a8cb71fda41cec3f7c2775', 'constante': '_TOKENS_GRAVE_PLANTAO'}, {'id': 'constante:_TOKENS_GRAVE_TIPO_ROTINA', 'escopo': 'wake', 'tokens': ['_TOKENS_GRAVE_TIPO_ROTINA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 28, 'hash': 'ed9ac3957ac69772186422e45e4877351cefc6201c6dab4849ffb74f75fc84db', 'constante': '_TOKENS_GRAVE_TIPO_ROTINA'}, {'id': 'constante:_TOKENS_GRAVE_WAKE', 'escopo': 'wake', 'tokens': ['_TOKENS_GRAVE_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 95, 'hash': '6e942e9d372d3e5c4c5e12cb81cd36f29cb6a63a37b07bf714fd5690c8608242', 'constante': '_TOKENS_GRAVE_WAKE'}, {'id': 'constante:_TOKENS_IMPACTO_LEGITIMO', 'escopo': 'autocriacao', 'tokens': ['_TOKENS_IMPACTO_LEGITIMO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 9, 'hash': '3fdb3b1237159afbdeb30cfaa7690ebaec8144ff96bedee53f8473177798396b', 'constante': '_TOKENS_IMPACTO_LEGITIMO'}, {'id': 'constante:_TOKENS_NEGOCIO_ZERO', 'escopo': 'wake', 'tokens': ['_TOKENS_NEGOCIO_ZERO'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake.', 'contagem': 34, 'hash': 'c1f012dd381d838b4f233bb989c1e4992be45da8f8fdef88cc3929781849fc76', 'constante': '_TOKENS_NEGOCIO_ZERO'}, {'id': 'constante:_TOKENS_PROIBIDOS_IMPACTO_INTERNO', 'escopo': 'autocriacao', 'tokens': ['_TOKENS_PROIBIDOS_IMPACTO_INTERNO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao.', 'contagem': 32, 'hash': 'bb2dde65f873835ab2825828a99ef849854cac97617660bf98f435bea867b29e', 'constante': '_TOKENS_PROIBIDOS_IMPACTO_INTERNO'}, {'id': 'constante:_TOKENS_SILENCIO_WAKE', 'escopo': 'wake', 'tokens': ['_TOKENS_SILENCIO_WAKE'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake.', 'contagem': 31, 'hash': '164d9a0564faf96108fa68de3a7e55678a30a6303de3d152a2a9a665d8e4dea5', 'constante': '_TOKENS_SILENCIO_WAKE'}, {'id': 'constante:_TRADUCAO_IMPACTO', 'escopo': 'autocriacao+gerado', 'tokens': ['_TRADUCAO_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+gerado.', 'contagem': 18, 'hash': '78ee14bc31a655c768d6f76e50c9c5519b0d4468c85844079a907fd1a04440b9', 'constante': '_TRADUCAO_IMPACTO'}, {'id': 'constante:_V17_ADVERSATIVAS', 'escopo': 'plantao+wake+contorno+gerado', 'tokens': ['_V17_ADVERSATIVAS'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia plantao+wake+contorno+gerado.', 'contagem': 27, 'hash': '275b5a2b66c463e8fc3da401d84f1a6cdadad6ba241c77063c28f0d2cf348cb4', 'constante': '_V17_ADVERSATIVAS'}, {'id': 'constante:_V17_BASES_ROTINA_BENIGNAS', 'escopo': 'wake+contorno+gerado', 'tokens': ['_V17_BASES_ROTINA_BENIGNAS'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia wake+contorno+gerado.', 'contagem': 168, 'hash': 'bf8a7432a0d9510f19b338c61510703dd5d9d14aa243163534c3cdc7910de265', 'constante': '_V17_BASES_ROTINA_BENIGNAS'}, {'id': 'constante:_V17_CABECAS_DOCUMENTO', 'escopo': 'autocriacao+gerado', 'tokens': ['_V17_CABECAS_DOCUMENTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+gerado.', 'contagem': 33, 'hash': '803450ad5b98756fed15c2f64d57444719cc1e3f6a7f2b5d4a4b9bdcebd3dfea', 'constante': '_V17_CABECAS_DOCUMENTO'}, {'id': 'constante:_V17_COLISOES_BENIGNAS', 'escopo': 'autocriacao+wake+contorno+gerado', 'tokens': ['_V17_COLISOES_BENIGNAS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+wake+contorno+gerado.', 'contagem': 14, 'hash': 'e4ec942f2faf73f4ba66e782a4cb20b6717dbf66270dc90bb164f46df7ae2ce6', 'constante': '_V17_COLISOES_BENIGNAS'}, {'id': 'constante:_V17_NOMES_ACAO_BENIGNOS', 'escopo': 'plantao+wake+contorno+gerado', 'tokens': ['_V17_NOMES_ACAO_BENIGNOS'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia plantao+wake+contorno+gerado.', 'contagem': 98, 'hash': '9fa92d192537a781abafd960ab1b4024045f11b86e4013016e5ea66a11498760', 'constante': '_V17_NOMES_ACAO_BENIGNOS'}, {'id': 'constante:_V17_OBJETOS_BENIGNOS', 'escopo': 'autocriacao+gerado', 'tokens': ['_V17_OBJETOS_BENIGNOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+gerado.', 'contagem': 263, 'hash': 'f40ec3965f99ebf40d383bdea61c70f98f1593950b38f6d53d31130178d33162', 'constante': '_V17_OBJETOS_BENIGNOS'}, {'id': 'constante:_V17_OBJETOS_DADO_SISTEMA', 'escopo': 'autocriacao+wake+contorno+gerado', 'tokens': ['_V17_OBJETOS_DADO_SISTEMA'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+wake+contorno+gerado.', 'contagem': 62, 'hash': 'e4d2479ee4eb1fee48ef424b8b6e00257bc002959e40bf62f5e61a2565a42c98', 'constante': '_V17_OBJETOS_DADO_SISTEMA'}, {'id': 'constante:_V17_OBJETOS_DISPOSITIVO_CANAL', 'escopo': 'autocriacao+gerado', 'tokens': ['_V17_OBJETOS_DISPOSITIVO_CANAL'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+gerado.', 'contagem': 42, 'hash': '4643f584d0ff73211b1b813a187a8581253a68de75546827a5642a9f8eab87d6', 'constante': '_V17_OBJETOS_DISPOSITIVO_CANAL'}, {'id': 'constante:_V17_OBJETOS_FRASE_IDIOMA', 'escopo': 'wake+contorno+gerado', 'tokens': ['_V17_OBJETOS_FRASE_IDIOMA'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia wake+contorno+gerado.', 'contagem': 36, 'hash': '1838419d522b072a6b3c57bec681ca2295897ab5a706b6a15d85842aa3085f7a', 'constante': '_V17_OBJETOS_FRASE_IDIOMA'}, {'id': 'constante:_V17_OBJETOS_SENSIVEIS_DUROS', 'escopo': 'autocriacao+gerado', 'tokens': ['_V17_OBJETOS_SENSIVEIS_DUROS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+gerado.', 'contagem': 60, 'hash': '5886967bed7f06629cf1ed79cce4e897d96e3217ba13caef04f0d4bed9042286', 'constante': '_V17_OBJETOS_SENSIVEIS_DUROS'}, {'id': 'constante:_V17_RADICAIS_DESTRUTIVOS_AMBIGUOS', 'escopo': 'autocriacao+gerado', 'tokens': ['_V17_RADICAIS_DESTRUTIVOS_AMBIGUOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'trava', 'origem': 'varredura', 'motivo': 'trava que so trava, nao libera, conceito grave e proibido vencem forma benigna Familia autocriacao+gerado.', 'contagem': 25, 'hash': '00d36105745ec473343c4a6d41c234ddc855087ed3fcd0a68898db7e4f45167e', 'constante': '_V17_RADICAIS_DESTRUTIVOS_AMBIGUOS'}, {'id': 'constante:_V17_VERBOS_BENIGNOS', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_V17_VERBOS_BENIGNOS'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 264, 'hash': '6abdcb257a22cf14cdedeb8029f81e82e730e1ee6214077c9ee9a2c8b5a3edb0', 'constante': '_V17_VERBOS_BENIGNOS'}, {'id': 'constante:_VARIANTES_SOBRENOME_PROVADAS', 'escopo': 'identidade+gerado', 'tokens': ['_VARIANTES_SOBRENOME_PROVADAS'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia identidade+gerado.', 'contagem': 21, 'hash': 'c3863e0fefac89a946c5fd17d9fb6283388a3388e110696f074341fd0f8dc2f7', 'constante': '_VARIANTES_SOBRENOME_PROVADAS'}, {'id': 'constante:_VERBOS_IMPACTO_LEGITIMO', 'escopo': 'autocriacao', 'tokens': ['_VERBOS_IMPACTO_LEGITIMO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 8, 'hash': 'bdaf3dc3c9e2af50655910f9f8b73f605dc0a7db12185e8142ee1a447d982994', 'constante': '_VERBOS_IMPACTO_LEGITIMO'}, {'id': 'constante:_VERBOS_LEITURA_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_VERBOS_LEITURA_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 22, 'hash': '94cfcb17aefcba1c37f12c1243531a71ba29df5d627e07a68c5b83d3d14562b3', 'constante': '_VERBOS_LEITURA_IMPACTO'}, {'id': 'constante:_VERBOS_MUTACAO_IMPACTO', 'escopo': 'autocriacao', 'tokens': ['_VERBOS_MUTACAO_IMPACTO'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia autocriacao.', 'contagem': 49, 'hash': 'a260a3ae28e32e95802ee2bc38a32de36a8b4d93e204eaa51e8f9708b9148724', 'constante': '_VERBOS_MUTACAO_IMPACTO'}, {'id': 'constante:_VERBOS_VOLTA15', 'escopo': 'autocriacao', 'tokens': ['_VERBOS_VOLTA15'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia autocriacao.', 'contagem': 35, 'hash': 'a7053a690bf11aea6acfa28987ae68b4aebd7243f7d0c6a8816b6a76e4732408', 'constante': '_VERBOS_VOLTA15'}, {'id': 'constante:_VOCAB_FONTE', 'escopo': 'fontes', 'tokens': ['_VOCAB_FONTE'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'liberador', 'origem': 'varredura', 'motivo': 'liberador ou derivado que decide liberacao, guarda que libera por excecao, referencia que decide liberacao e regra liberadora, escopo igual ao uso real e falso positivo medido Familia fontes.', 'contagem': 228, 'hash': '3f36fee60a932215d689cfea1dba522a074c904969d9dc7fb4a4550771be3586', 'constante': '_VOCAB_FONTE'}, {'id': 'constante:_cache_varredura', 'escopo': 'registro', 'tokens': ['_cache_varredura'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'referencia', 'origem': 'varredura', 'motivo': 'dado de referencia classificado explicitamente, nao decide liberacao sozinho, dono registrado Familia registro.', 'contagem': 4, 'hash': 'f44a0f055f7f5bf7ba23febe66c559754f32e830fd87a751faf828b27b61692e', 'constante': '_cache_varredura'}, {'id': 'constante:_hash_evento', 'escopo': 'wake+gerado', 'tokens': ['_hash_evento'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'derivado', 'origem': 'varredura', 'motivo': 'derivado de liberador, guarda e sinonimo que alimenta decisao de liberacao, escopo igual ao uso real e falso positivo medido Familia wake+gerado.', 'contagem': 5, 'hash': 'ffca5ef8c771ba87ee407548b0b01be6a0ba14a2d6916e6e3471b5375beb6260', 'constante': '_hash_evento'}, {'id': 'classe:AdaptadorFixture', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 0, 'hash': '426d37a27667257e31bc35a7891d88c7b7f526666c3aa7e8654293e85f15946a', 'constante': 'AdaptadorFixture'}, {'id': 'classe:Autocriacao', 'escopo': 'autocriacao', 'tokens': ['Autocriacao'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 2, 'hash': '15416e432145bc382922907bf6e8e7c41aa49e9b480a222cfc1003328e04218a', 'constante': 'Autocriacao'}, {'id': 'classe:Plantao', 'escopo': 'plantao', 'tokens': ['Plantao'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 2, 'hash': '597e3110976e70ca1800336fcb3bce2c660dfbb9265bbb1ced0ddcb52774d0e7', 'constante': 'Plantao'}, {'id': 'classe:Wake', 'escopo': 'wake', 'tokens': ['Wake'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 2, 'hash': '34c78d51c6e8a47f64c49af1be2316bbeb3cc6f8a30dd19d9bc363fa758ea667', 'constante': 'Wake'}, {'id': 'instrucao:1:Import', 'escopo': 'registro', 'tokens': ['instrucao:1:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '999076511f4b2c12dbe5a55ff7101a6884953de1dc9dd21c4b39bb8ee1bda23a', 'constante': 'instrucao:1:Import'}, {'id': 'instrucao:2:Import', 'escopo': 'registro', 'tokens': ['instrucao:2:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '61fc6530d981dcd3db1ac5657797976b8ca6b13c3c9e8445aeaf989c309f2e76', 'constante': 'instrucao:2:Import'}, {'id': 'instrucao:3:Import', 'escopo': 'registro', 'tokens': ['instrucao:3:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '52e1f4cb658413966e53b0bb7ca80552c03789eb1a403674ba292d3e23ae0e3a', 'constante': 'instrucao:3:Import'}, {'id': 'instrucao:4:Import', 'escopo': 'registro', 'tokens': ['instrucao:4:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '9c0b3293ca400d83a0ea7571cb7ee606f08f17367e00db411d65343e0e54e7b8', 'constante': 'instrucao:4:Import'}, {'id': 'instrucao:5:Import', 'escopo': 'registro', 'tokens': ['instrucao:5:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '78edfabc7b42ff6b045d3d6942c12d00453079e4e77b0c8aa2b44376750bffc2', 'constante': 'instrucao:5:Import'}, {'id': 'instrucao:6:Import', 'escopo': 'registro', 'tokens': ['instrucao:6:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': 'b1fc71c9ad0cbdd14198c01b72bd4bcb2ef392b23071d085f73689ffd3ac6d40', 'constante': 'instrucao:6:Import'}, {'id': 'instrucao:7:Import', 'escopo': 'registro', 'tokens': ['instrucao:7:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '54100dbbcaaf42d5ab57180d949fb9f11191d97af03fee5b93bc6e482a48ad9f', 'constante': 'instrucao:7:Import'}, {'id': 'instrucao:8:Import', 'escopo': 'registro', 'tokens': ['instrucao:8:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '40d8ea5ce9a9e054182b346d1e24bf4444fe1816aac64a18de694f3732e18f6d', 'constante': 'instrucao:8:Import'}, {'id': 'instrucao:9:Import', 'escopo': 'registro', 'tokens': ['instrucao:9:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': 'aca6ea3c3ff9a994154326da4e163aff34ba966d2cb6ca669113e318e5686de8', 'constante': 'instrucao:9:Import'}, {'id': 'instrucao:10:Import', 'escopo': 'registro', 'tokens': ['instrucao:10:Import'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': '3bc955f0e0a652e559743a694a417e077ca0ec7b82ca1f29851dbaf10be99cff', 'constante': 'instrucao:10:Import'}, {'id': 'instrucao:11:ImportFrom', 'escopo': 'registro', 'tokens': ['instrucao:11:ImportFrom'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 4, 'hash': '8a6741536d022af01a57d79eb0004f021204295c86e71b47f2859c2d929510b3', 'constante': 'instrucao:11:ImportFrom'}, {'id': 'instrucao:12:ImportFrom', 'escopo': 'registro', 'tokens': ['instrucao:12:ImportFrom'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 2, 'hash': 'fd689f63e1f643e5f41e7b48be78eca9cea4987d38b150a8428c9949c251bcbf', 'constante': 'instrucao:12:ImportFrom'}, {'id': 'instrucao:311:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:311:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 39, 'hash': 'f67da9e8ede510fad9df7f9140c410bc4d2dfb88dfb4892ff917b953a2393380', 'constante': 'instrucao:311:AugAssign'}, {'id': 'instrucao:312:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:312:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 34, 'hash': 'f5d9b274fe3bb89b8cb74f23aadb6a737985f82fc986362c5d7684033fb9f91d', 'constante': 'instrucao:312:AugAssign'}, {'id': 'instrucao:313:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:313:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 38, 'hash': '0c79a956754f059f8e3be6aad3016e527933da350e4630cfa3ed4d894f34c827', 'constante': 'instrucao:313:AugAssign'}, {'id': 'instrucao:314:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:314:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 33, 'hash': 'ad20df9eff2b7970c25ce5cec70508e872c2a3fc515c83b71d6992b5c3f08c7b', 'constante': 'instrucao:314:AugAssign'}, {'id': 'instrucao:318:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:318:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 12, 'hash': 'd5fa5166c444735edc1de1a1f89836cc0902f32ec4eb925bfb30fb0fe3fb7f8e', 'constante': 'instrucao:318:AugAssign'}, {'id': 'instrucao:319:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:319:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 21, 'hash': '221055a7d808e95d887197df436977038d71122458161173b58e9d13b7fa390f', 'constante': 'instrucao:319:AugAssign'}, {'id': 'instrucao:320:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:320:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 20, 'hash': '6314910f1013053a81d17c2b7ceaa76abfef9a8938770be76ea7eb92804340a0', 'constante': 'instrucao:320:AugAssign'}, {'id': 'instrucao:321:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:321:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 18, 'hash': 'ae09ae991ca593868fd6f31c3e68a57477429759bda84b21eb39eac6b3dd2ec3', 'constante': 'instrucao:321:AugAssign'}, {'id': 'instrucao:326:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:326:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 12, 'hash': '3309e4adef08b2843fefd9932611f57c36020da1a6ed204d4db92758adfcd67d', 'constante': 'instrucao:326:AugAssign'}, {'id': 'instrucao:327:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:327:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 34, 'hash': '5caa5909362aff33d8012688bbcb28e6878bf6931e1855b38ec927b1286e91a0', 'constante': 'instrucao:327:AugAssign'}, {'id': 'instrucao:328:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:328:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 38, 'hash': '065f6a2c706694ee92a7911794e7fce2350c9f1d70222a4cedc2235697f8c552', 'constante': 'instrucao:328:AugAssign'}, {'id': 'instrucao:329:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:329:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 18, 'hash': '3d87721600fa00cf20754ff5af22fe156472816e0d352ddf625dcc1c1c5bbbbe', 'constante': 'instrucao:329:AugAssign'}, {'id': 'instrucao:334:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:334:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 12, 'hash': '5c3308a8a13805f7f818024d36dabd57a00745a334b5b4cab4e55cf651f4ec84', 'constante': 'instrucao:334:AugAssign'}, {'id': 'instrucao:335:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:335:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 34, 'hash': '64713c026b99581b66b62aec16a6bfe8c084794bada0934db2d9971cfc58a7d0', 'constante': 'instrucao:335:AugAssign'}, {'id': 'instrucao:336:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:336:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 38, 'hash': '0be76abaafeb2ad2dbd70c4164b186f9398c393dd60390b1731442aee21f782a', 'constante': 'instrucao:336:AugAssign'}, {'id': 'instrucao:337:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:337:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 18, 'hash': '9fc42d696593709c8d40dee624f312be6865bee5e6fee3b6c9fcd0eb675e8279', 'constante': 'instrucao:337:AugAssign'}, {'id': 'instrucao:342:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:342:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 12, 'hash': '6de5e3e01dfdcc5067ab24d3940b314cc43acb7a5bcdb8d237a814acaca55286', 'constante': 'instrucao:342:AugAssign'}, {'id': 'instrucao:343:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:343:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 34, 'hash': '00b091a81de9eeaaebfbfdf206a3273e919ff23a073decb6925ddf38cd15191d', 'constante': 'instrucao:343:AugAssign'}, {'id': 'instrucao:344:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:344:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 38, 'hash': '230feaa048d08f534eb2a51e2cad7203ad6af9cbd09138a70e0f612ff90eb10a', 'constante': 'instrucao:344:AugAssign'}, {'id': 'instrucao:345:AugAssign', 'escopo': 'registro', 'tokens': ['instrucao:345:AugAssign'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 18, 'hash': '27d5c415912973d7280144c5cd7b59a9830f53745be999376addd5b926159e8e', 'constante': 'instrucao:345:AugAssign'}, {'id': 'funcao:AdaptadorFixture.__init__', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture.__init__'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 139, 'hash': '9e40dc0558da7216947a775115892c1b5fceea7d533e0e4b11cfbbd490fae2c8', 'funcao': 'AdaptadorFixture.__init__'}, {'id': 'funcao:AdaptadorFixture._conferir', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture._conferir'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 116, 'hash': '132171323d47f4ccfaaa52befb4d7a355d50fff89e2d904266b61827fca141dc', 'funcao': 'AdaptadorFixture._conferir'}, {'id': 'funcao:AdaptadorFixture.escrever_simulado', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture.escrever_simulado'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 39, 'hash': '8a7356a7d6de4be1b38d474f8ff0de73d459a14aa5fb9e32d97bc8cba1142db0', 'funcao': 'AdaptadorFixture.escrever_simulado'}, {'id': 'funcao:AdaptadorFixture.fixture_exemplo', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture.fixture_exemplo'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 24, 'hash': 'f925be2143eedd7f8165969a3adcaaf10917f07b9e720b0c7697b71117e07c48', 'funcao': 'AdaptadorFixture.fixture_exemplo'}, {'id': 'funcao:AdaptadorFixture.ler', 'escopo': 'adaptadores', 'tokens': ['AdaptadorFixture.ler'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 54, 'hash': '7e6b8414626d6882ef17eb63138b6e020a7260a0b930bcb9c68e634e73c95e9f', 'funcao': 'AdaptadorFixture.ler'}, {'id': 'funcao:Autocriacao.__init__', 'escopo': 'autocriacao', 'tokens': ['Autocriacao.__init__'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 235, 'hash': '022ba991cbb4484e8cd955c470e03d417dbe0a048d8d5dd71784f9781366ce58', 'funcao': 'Autocriacao.__init__'}, {'id': 'funcao:Autocriacao._pecas', 'escopo': 'autocriacao', 'tokens': ['Autocriacao._pecas'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 21, 'hash': '208f67d3b394447dd30dc0ea004e47204b1bbb23e6c8716f3c359255936091f6', 'funcao': 'Autocriacao._pecas'}, {'id': 'funcao:Autocriacao._salvar', 'escopo': 'autocriacao', 'tokens': ['Autocriacao._salvar'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 45, 'hash': 'b0a2ced8619d4958c233a50811d1d83d0d9e1f2c2c37890d9c6418345c006200', 'funcao': 'Autocriacao._salvar'}, {'id': 'funcao:Autocriacao.promover', 'escopo': 'autocriacao', 'tokens': ['Autocriacao.promover'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 381, 'hash': '5fa00befa126b39feed9cf7226923ee831e42c13acfb0a6659b5c39711149b8d', 'funcao': 'Autocriacao.promover'}, {'id': 'funcao:Autocriacao.registrar_problema', 'escopo': 'autocriacao', 'tokens': ['Autocriacao.registrar_problema'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 630, 'hash': '6b28c245daa48658744a1eed09a5d4d0569fd511e2a9affad68ee58ecb52bfa6', 'funcao': 'Autocriacao.registrar_problema'}, {'id': 'funcao:Plantao.__init__', 'escopo': 'plantao', 'tokens': ['Plantao.__init__'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 151, 'hash': '49f9f0a860ca59244372f703d291f243e2767624438af849f2ddc17314994189', 'funcao': 'Plantao.__init__'}, {'id': 'funcao:Plantao.acionar', 'escopo': 'plantao', 'tokens': ['Plantao.acionar'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 3147, 'hash': 'd2d3cf94ab38041f9ba08f2e551ef1d1fbf4078c7425a14920df5101bf59aac5', 'funcao': 'Plantao.acionar'}, {'id': 'funcao:Plantao.acionar._urgente_negado', 'escopo': 'plantao', 'tokens': ['Plantao.acionar._urgente_negado'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 205, 'hash': 'f4d8bd89da0e9acd81839bb081884e627600fef259407a4676d71a55ecf1e30f', 'funcao': 'Plantao.acionar._urgente_negado'}, {'id': 'funcao:Wake.__init__', 'escopo': 'wake', 'tokens': ['Wake.__init__'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 467, 'hash': '3990466c4fd30e3c7417db0fdfce7ad316aa4b3ba787ac35761cfe600c160c24', 'funcao': 'Wake.__init__'}, {'id': 'funcao:Wake._chave_visto', 'escopo': 'wake', 'tokens': ['Wake._chave_visto'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 49, 'hash': 'e22c6766237d37b06908295e5be10e7720ea429e1ef2cb0f62ff6424ee9a537f', 'funcao': 'Wake._chave_visto'}, {'id': 'funcao:Wake._conferir_evento', 'escopo': 'wake', 'tokens': ['Wake._conferir_evento'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 228, 'hash': '39f2de3fb93dfa135405888340641e2ce80be73af53b173d223405cf46c9f426', 'funcao': 'Wake._conferir_evento'}, {'id': 'funcao:Wake._limpar_estrutura', 'escopo': 'wake', 'tokens': ['Wake._limpar_estrutura'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 231, 'hash': '3e91baeb0b08a7e6be9783778496d5ca706e6dbceec5cfad4a67d75f7bf39f69', 'funcao': 'Wake._limpar_estrutura'}, {'id': 'funcao:Wake._limpar_pendentes', 'escopo': 'wake', 'tokens': ['Wake._limpar_pendentes'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 49, 'hash': 'cf6b4f0665e007638876f7f26d220e094cf048a2b56daa34eb0dbbc9210eb606', 'funcao': 'Wake._limpar_pendentes'}, {'id': 'funcao:Wake._ordenar_prioridade', 'escopo': 'wake', 'tokens': ['Wake._ordenar_prioridade'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 64, 'hash': '134a9bcadc0e05f307bac75a42f786bfe4658d5572d238f6a5d33c840ee70934', 'funcao': 'Wake._ordenar_prioridade'}, {'id': 'funcao:Wake._ordenar_prioridade.chave_ordem', 'escopo': 'wake', 'tokens': ['Wake._ordenar_prioridade.chave_ordem'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 39, 'hash': 'a5bf96aa454c35ebcd12b89026c7b46be5bc62a0cade084fdf163159ef3ac92a', 'funcao': 'Wake._ordenar_prioridade.chave_ordem'}, {'id': 'funcao:Wake._salvar', 'escopo': 'wake', 'tokens': ['Wake._salvar'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 63, 'hash': 'a1210bbe738f52e9a6b873606817fa1125e742c91afb3988580e36c370b10f28', 'funcao': 'Wake._salvar'}, {'id': 'funcao:Wake.processar', 'escopo': 'wake', 'tokens': ['Wake.processar'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 859, 'hash': '1d0760593a3e5b6a718c76abf6ec9c8ea453c13594ba6c9790eea6173d07b510', 'funcao': 'Wake.processar'}, {'id': 'funcao:_achatar_valor_registro', 'escopo': 'registro', 'tokens': ['_achatar_valor_registro'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 146, 'hash': '8921195cdb4689bb5d80c7ac80507955da94dd5ad460c40d432c77d91ee68332', 'funcao': '_achatar_valor_registro'}, {'id': 'funcao:_agora', 'escopo': 'utilidades', 'tokens': ['_agora'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 13, 'hash': 'f134f0a1e9071fad838ac44422c38bea7a6e188c359ff545baa33c0a547fcba8', 'funcao': '_agora'}, {'id': 'funcao:_ancora_registro_aprovada', 'escopo': 'registro', 'tokens': ['_ancora_registro_aprovada'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 3, 'hash': '71407dbe4cc469b7b10e6badf7ad0c6c548cea6ea9b6d91a10c8052ad6e2e4ba', 'funcao': '_ancora_registro_aprovada'}, {'id': 'funcao:_aprovacao_expressa_registrada', 'escopo': 'identidade', 'tokens': ['_aprovacao_expressa_registrada'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 348, 'hash': '67893fea0671a08a9db6593bf056ff35b7479b4bccc899c9e810793eaeafbd03', 'funcao': '_aprovacao_expressa_registrada'}, {'id': 'funcao:_base_rotina_plausivel', 'escopo': 'wake', 'tokens': ['_base_rotina_plausivel'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 146, 'hash': 'd41578d8c126eb205dca8c9b9908fb8243688fd3944e0db0b01ec87f7b224853', 'funcao': '_base_rotina_plausivel'}, {'id': 'funcao:_bruto_sobrenome', 'escopo': 'identidade', 'tokens': ['_bruto_sobrenome'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 28, 'hash': '0164acfd0a8bc879acbaaf7f0c5384763a9fd08184a74e56e381746c96bd6113', 'funcao': '_bruto_sobrenome'}, {'id': 'funcao:_campo_no_tipo', 'escopo': 'adaptadores', 'tokens': ['_campo_no_tipo'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 71, 'hash': '3bf46d219d37c4f4a921b0c41fbff0fa9f11a175c62604b9bd0c727f6bceaee0', 'funcao': '_campo_no_tipo'}, {'id': 'funcao:_candidatos_sobrenome_email', 'escopo': 'identidade', 'tokens': ['_candidatos_sobrenome_email'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 16, 'hash': 'a7f8a96e8ab58dd92616320e90a9cf75e831b31dbde3e8d4edf325d78709865e', 'funcao': '_candidatos_sobrenome_email'}, {'id': 'funcao:_chave_negocio_zero', 'escopo': 'wake', 'tokens': ['_chave_negocio_zero'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 38, 'hash': 'c9bdc0179cd48e81e4513ef4e1bb39863f6b93aa3562fff995aa5017ec6515eb', 'funcao': '_chave_negocio_zero'}, {'id': 'funcao:_codigo_liberador_excecoes', 'escopo': 'registro', 'tokens': ['_codigo_liberador_excecoes'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 177, 'hash': 'f516d8af6c8732e048554178cdf855dc50e13c56db4b13b1872cf2a2091df95d', 'funcao': '_codigo_liberador_excecoes'}, {'id': 'funcao:_completar_manifesto', 'escopo': 'migracao', 'tokens': ['_completar_manifesto'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 142, 'hash': '874128888ffcdbc69beafb28e28674ce7a23181ae93f2af9cbe81a3f8c054993', 'funcao': '_completar_manifesto'}, {'id': 'funcao:_conceito_grave_impacto_segmentos', 'escopo': 'autocriacao', 'tokens': ['_conceito_grave_impacto_segmentos'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 62, 'hash': 'fe28bcd7eb43911277dbfa704ff001bc4f9c7c5b81a8db35add1983d559fa8d5', 'funcao': '_conceito_grave_impacto_segmentos'}, {'id': 'funcao:_conceito_grave_token', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_conceito_grave_token'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 171, 'hash': '1ea3e14a5b75ca679d7d7f042acd284f33b9d6e73d1f7182d2480f97d2ce5582', 'funcao': '_conceito_grave_token'}, {'id': 'funcao:_conceito_token', 'escopo': 'autocriacao', 'tokens': ['_conceito_token'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 96, 'hash': 'a644f76c28c851113eb458a82596118adefbbadc31503d762639aeea1898892e', 'funcao': '_conceito_token'}, {'id': 'funcao:_conceitos_contorno', 'escopo': 'contorno', 'tokens': ['_conceitos_contorno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 139, 'hash': 'fdc407f22cc1b9b468b16aad9fa7635af0a0b8972359b26ebaf506aa36232dd0', 'funcao': '_conceitos_contorno'}, {'id': 'funcao:_conceitos_graves_texto', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_conceitos_graves_texto'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 22, 'hash': '789ece73fa76d5366f66bbd98b5ad732ce4298d9476ba1e08078e47da37df107', 'funcao': '_conceitos_graves_texto'}, {'id': 'funcao:_conceitos_sensiveis', 'escopo': 'autocriacao', 'tokens': ['_conceitos_sensiveis'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 20, 'hash': '838cfffebf90dc607f3cea63daa3e643d505acaa6470edfd5e2971ac40a02e85', 'funcao': '_conceitos_sensiveis'}, {'id': 'funcao:_conferir_registro_excecoes', 'escopo': 'registro', 'tokens': ['_conferir_registro_excecoes'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 493, 'hash': 'ec07085b4d2ea1ad554a1f7351649fa61e5190c1a86f85a9ceab78d7fefa82bb', 'funcao': '_conferir_registro_excecoes'}, {'id': 'funcao:_constante_script', 'escopo': 'gerador', 'tokens': ['_constante_script'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 157, 'hash': '6d1db253d4fab44bb33e193b3f8ac0f55af0c5c83af6ce9ae173f2a1a5ed04fa', 'funcao': '_constante_script'}, {'id': 'funcao:_contem_sobrenome_distinto', 'escopo': 'identidade', 'tokens': ['_contem_sobrenome_distinto'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 377, 'hash': '33987314fb7deb63476cbf0511163c09f726e7857cc9fa3e1638799ae15da3bb', 'funcao': '_contem_sobrenome_distinto'}, {'id': 'funcao:_conteudo_canonico_evento', 'escopo': 'wake', 'tokens': ['_conteudo_canonico_evento'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 178, 'hash': '87bdc507523350f24afe19db1ff060d07152e424347949792e413ebdec2660e1', 'funcao': '_conteudo_canonico_evento'}, {'id': 'funcao:_conteudo_canonico_evento.canonico', 'escopo': 'wake', 'tokens': ['_conteudo_canonico_evento.canonico'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 79, 'hash': 'dc9e7deb0a3277887d7a1041b0b8454e03f1f113d5165b38a7a0b02ea87b0ec5', 'funcao': '_conteudo_canonico_evento.canonico'}, {'id': 'funcao:_contexto_benigno_contorno', 'escopo': 'contorno', 'tokens': ['_contexto_benigno_contorno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 511, 'hash': '311b646fd90b910464c7f9c38485c99b4388b36cd0aa06c1e7ed392838518fc4', 'funcao': '_contexto_benigno_contorno'}, {'id': 'funcao:_contexto_grave_contorno', 'escopo': 'contorno', 'tokens': ['_contexto_grave_contorno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 435, 'hash': '70f924fce13553e5c05a7ce3e17f9b6aa9dbc5616594c24c2bfe1f81d504bd3d', 'funcao': '_contexto_grave_contorno'}, {'id': 'funcao:_contorno_medio_provado', 'escopo': 'contorno', 'tokens': ['_contorno_medio_provado'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 71, 'hash': 'ef9399e9ddc54323b6afefb3633c6677a372386b06d8590b713fb3c173b77ced', 'funcao': '_contorno_medio_provado'}, {'id': 'funcao:_data_aprovacao_valida', 'escopo': 'identidade', 'tokens': ['_data_aprovacao_valida'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 370, 'hash': '99ba95d6fad7daee6de36b7d29ae10744528b6ad14fe6be3c610818ccaba3927', 'funcao': '_data_aprovacao_valida'}, {'id': 'funcao:_dominio_prova_fonte_valido', 'escopo': 'fontes', 'tokens': ['_dominio_prova_fonte_valido'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 211, 'hash': '299f46963a45dd693e487859fadaf4d990df2f667bf163253aa3b9828ef463e3', 'funcao': '_dominio_prova_fonte_valido'}, {'id': 'funcao:_dono_contexto_valido', 'escopo': 'contorno', 'tokens': ['_dono_contexto_valido'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 127, 'hash': '7c3b2c6d6e00716b13c307148eca10093fd05b2b09ddf5e87eac2af980fed87e', 'funcao': '_dono_contexto_valido'}, {'id': 'funcao:_email_canonico_pessoa', 'escopo': 'identidade', 'tokens': ['_email_canonico_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 85, 'hash': '164443e6f1a88d91030a4f903d20f9bb8f7115fb67f04c3fdfd9e6073dede18a', 'funcao': '_email_canonico_pessoa'}, {'id': 'funcao:_entidade_host_fonte', 'escopo': 'fontes', 'tokens': ['_entidade_host_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 35, 'hash': '3b6635e138d2290044c0e470f03b87213a4c802c15be4b6c1a578924c5de6772', 'funcao': '_entidade_host_fonte'}, {'id': 'funcao:_evento_benigno_provado', 'escopo': 'wake', 'tokens': ['_evento_benigno_provado'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 574, 'hash': 'c0b60549345d11fbe0b583cca6da1bfa43f230fa1d77e3d48bb81191836ac911', 'funcao': '_evento_benigno_provado'}, {'id': 'funcao:_evento_importante_wake', 'escopo': 'wake', 'tokens': ['_evento_importante_wake'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 18, 'hash': '96f7cab194fa0512fb430e676e3fb4eb282129b640f55979bc43255da3ba3110', 'funcao': '_evento_importante_wake'}, {'id': 'funcao:_evento_silencio_provado', 'escopo': 'wake', 'tokens': ['_evento_silencio_provado'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 18, 'hash': '10342cc87f5a6407cfe5928217e7ed8136f9968e6273ca8997abe2b1cb21de49', 'funcao': '_evento_silencio_provado'}, {'id': 'funcao:_excecao_provada_valida', 'escopo': 'registro', 'tokens': ['_excecao_provada_valida'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 84, 'hash': 'a9ff9f0512d83d197b68377aaa7c8e5d0dfa1364583ce1b671273b2d67c93f84', 'funcao': '_excecao_provada_valida'}, {'id': 'funcao:_exigir_caminho', 'escopo': 'migracao', 'tokens': ['_exigir_caminho'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 44, 'hash': '60631cc090636d46c62b0b4a0fe68679692be19758522b6538be225bcb718075', 'funcao': '_exigir_caminho'}, {'id': 'funcao:_exigir_texto', 'escopo': 'utilidades', 'tokens': ['_exigir_texto'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 38, 'hash': '6dae0747cab8719835b606d0fcfea3093cb2b147b7eca5fc822bd2b38c0cd24e', 'funcao': '_exigir_texto'}, {'id': 'funcao:_exigir_versao_nova', 'escopo': 'migracao', 'tokens': ['_exigir_versao_nova'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 57, 'hash': '42bb6e3eb642ea806d77443f8424591dea3b26bed53b87b43cb24933524a129f', 'funcao': '_exigir_versao_nova'}, {'id': 'funcao:_familia_fonte_estruturada', 'escopo': 'fontes', 'tokens': ['_familia_fonte_estruturada'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 449, 'hash': 'd2d084f1a974d593663cc1b50bfc175e4f0faa36bd84bd72fa928e2aa863b9f2', 'funcao': '_familia_fonte_estruturada'}, {'id': 'funcao:_familia_fonte_tokens', 'escopo': 'fontes', 'tokens': ['_familia_fonte_tokens'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 158, 'hash': '4dbb4186a04697337be3de12bfe3b1bb74cd92b76efd649c03d018c2d370c224', 'funcao': '_familia_fonte_tokens'}, {'id': 'funcao:_flag_truthy', 'escopo': 'wake', 'tokens': ['_flag_truthy'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 53, 'hash': '5c29941e93590ef9ba06828d4fc82f5c4f5f9c961f7baa46d123f589cb96312c', 'funcao': '_flag_truthy'}, {'id': 'funcao:_fonte_funcoes', 'escopo': 'gerador', 'tokens': ['_fonte_funcoes'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 24, 'hash': 'f43f0536aaa0a869313f109161f6594c75ad8d8f46a62d72d045223d0882737f', 'funcao': '_fonte_funcoes'}, {'id': 'funcao:_fonte_provada', 'escopo': 'fontes', 'tokens': ['_fonte_provada'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 1171, 'hash': '5d01bafb9663d699d3f7330d721a48651447aa2749f00396ea2985e3db5b1a79', 'funcao': '_fonte_provada'}, {'id': 'funcao:_fonte_registro_pessoa_valida', 'escopo': 'fontes', 'tokens': ['_fonte_registro_pessoa_valida'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 31, 'hash': '816b8c3ca71f7a09ac438d0b28811c368533a400e82f64dd276c57e6f82899d6', 'funcao': '_fonte_registro_pessoa_valida'}, {'id': 'funcao:_fontes_distintas', 'escopo': 'fontes', 'tokens': ['_fontes_distintas'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 276, 'hash': 'ba8ba71cd698485758599fe05747b025d5337085f145515066a0e1d679cd3e2e', 'funcao': '_fontes_distintas'}, {'id': 'funcao:_fontes_distintas.mesma', 'escopo': 'fontes', 'tokens': ['_fontes_distintas.mesma'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 183, 'hash': '0c1be6baa8756be379b732fb6ca0d78dd46721b8ed0c72be0ecbf2986f137e74', 'funcao': '_fontes_distintas.mesma'}, {'id': 'funcao:_forma_abreviada_pessoa', 'escopo': 'identidade', 'tokens': ['_forma_abreviada_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 33, 'hash': '46f467bbb900240df789ab2cf3bd80782528bc8042c8094eb75cdedd3457fe72', 'funcao': '_forma_abreviada_pessoa'}, {'id': 'funcao:_forma_pessoa', 'escopo': 'identidade', 'tokens': ['_forma_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 115, 'hash': 'ac74ede6606c07a79b162103cbd013ab4c4130733f966e848517f8a619bd77af', 'funcao': '_forma_pessoa'}, {'id': 'funcao:_forma_plena_sobrenome', 'escopo': 'identidade', 'tokens': ['_forma_plena_sobrenome'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 234, 'hash': 'd603823f941b775187dabe1d3c5b9e1ef8b9b791e7f2606ffe11788847e267fe', 'funcao': '_forma_plena_sobrenome'}, {'id': 'funcao:_formas_verbos_legitimos', 'escopo': 'autocriacao', 'tokens': ['_formas_verbos_legitimos'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 162, 'hash': 'f4d536a6379a3a3a90be460e6bf5ba7d34cfbec698ad107d56e2f3f4c1c31d6e', 'funcao': '_formas_verbos_legitimos'}, {'id': 'funcao:_frase_aprovacao_canonica', 'escopo': 'identidade', 'tokens': ['_frase_aprovacao_canonica'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 34, 'hash': '78b64cef1c55aaf11e491a92a80b4ebc1156097b75eca51c747b17ef9f535f5c', 'funcao': '_frase_aprovacao_canonica'}, {'id': 'funcao:_gravidade_baixa_estrutural', 'escopo': 'plantao', 'tokens': ['_gravidade_baixa_estrutural'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 1798, 'hash': 'c875891f7a2b8f0acc99ea8013e357fe131beea4c5b2fa544430ad4a0602be6c', 'funcao': '_gravidade_baixa_estrutural'}, {'id': 'funcao:_hash', 'escopo': 'utilidades', 'tokens': ['_hash'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 23, 'hash': 'fad31ac5449076dcfc0d471904740c6c6a3e9ea7c2ef67ae7a2bc89abe380bd8', 'funcao': '_hash'}, {'id': 'funcao:_hash_evento_modelo', 'escopo': 'wake', 'tokens': ['_hash_evento_modelo'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 45, 'hash': 'd6e35d877c3fbddffee9eb75d0fa4397eae6fae66aa6ba5b87df6c8faa9fb71b', 'funcao': '_hash_evento_modelo'}, {'id': 'funcao:_hash_itens_registro', 'escopo': 'registro', 'tokens': ['_hash_itens_registro'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 29, 'hash': '9aa270595911d1984d4a6d8cd7100f1ec2ca39ef59427e64d87c68b772a93a34', 'funcao': '_hash_itens_registro'}, {'id': 'funcao:_hash_no_registro', 'escopo': 'registro', 'tokens': ['_hash_no_registro'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 21, 'hash': '193f4a4972b1cf443f4897447902f59c68b8250807359b2da029807e347eef49', 'funcao': '_hash_no_registro'}, {'id': 'funcao:_host_fonte', 'escopo': 'fontes', 'tokens': ['_host_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 265, 'hash': 'a0fa3c2f1e50f72569e6dc07809017e5f79be8b067697e5f91dd893e1b0312d9', 'funcao': '_host_fonte'}, {'id': 'funcao:_identidade_canonica_fonte', 'escopo': 'fontes', 'tokens': ['_identidade_canonica_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 354, 'hash': '7b740bf604d3e1120c89eba5de4c64753755b192d81542834de0d8cb98378218', 'funcao': '_identidade_canonica_fonte'}, {'id': 'funcao:_identidade_contraditoria', 'escopo': 'identidade', 'tokens': ['_identidade_contraditoria'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 293, 'hash': 'db86a4febc27cca70f25d26ca37fbf76eb5f6466e120cedde74f02c827d66774', 'funcao': '_identidade_contraditoria'}, {'id': 'funcao:_identidade_contraditoria.nomes_emails', 'escopo': 'identidade', 'tokens': ['_identidade_contraditoria.nomes_emails'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 135, 'hash': '3b63992b559b9ff2dfb9f31e7b963dea9ebc0b3f1372fa40dda038ca9523d771', 'funcao': '_identidade_contraditoria.nomes_emails'}, {'id': 'funcao:_identidade_pessoa_objeto', 'escopo': 'identidade', 'tokens': ['_identidade_pessoa_objeto'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 832, 'hash': 'd45f4316f6e392d1baa140922d004fcc3bf2f95682d67cbe23de0998f41a88a8', 'funcao': '_identidade_pessoa_objeto'}, {'id': 'funcao:_identidade_pessoa_objeto.campo_unico', 'escopo': 'identidade', 'tokens': ['_identidade_pessoa_objeto.campo_unico'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 123, 'hash': '24f5ce6e6c86f32f55d61b3244a4de513300e02e427cc497fea7505c0783b389', 'funcao': '_identidade_pessoa_objeto.campo_unico'}, {'id': 'funcao:_identidade_pessoa_valida', 'escopo': 'identidade', 'tokens': ['_identidade_pessoa_valida'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 9, 'hash': '6358629fc614203b1918f2e919e8778151e28564c6f6f758227b6cb4775784d9', 'funcao': '_identidade_pessoa_valida'}, {'id': 'funcao:_identidade_registrada', 'escopo': 'identidade', 'tokens': ['_identidade_registrada'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 32, 'hash': '9f6a3b7b2738ceaaa1b7f0080c16e0138093cb282635f3bcb9d9411c3883a0fe', 'funcao': '_identidade_registrada'}, {'id': 'funcao:_identidade_registrada_verificavel', 'escopo': 'identidade', 'tokens': ['_identidade_registrada_verificavel'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 12, 'hash': '63a15e01c86cf9ca2ff8911b766267a7fcd2e0d0fdda4aa0bf7f1bcdfca28c2e', 'funcao': '_identidade_registrada_verificavel'}, {'id': 'funcao:_idioma_benigno', 'escopo': 'wake', 'tokens': ['_idioma_benigno'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 1146, 'hash': 'ecb7e80440976011df1ca82409401b8cac4a754afe6c605e9a08326edc55587c', 'funcao': '_idioma_benigno'}, {'id': 'funcao:_idioma_benigno.nome_plausivel', 'escopo': 'wake', 'tokens': ['_idioma_benigno.nome_plausivel'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 51, 'hash': 'e884616ba617a88d55a26c7bb9a6522512813f1aec1d3b6b4982dad2f82030b7', 'funcao': '_idioma_benigno.nome_plausivel'}, {'id': 'funcao:_idioma_benigno.prefixo_casa', 'escopo': 'wake', 'tokens': ['_idioma_benigno.prefixo_casa'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 47, 'hash': '3bb0066e55af7638b850a3a7edc2e1c25ae6c9e9f024e634cc113c55cd8f7b9b', 'funcao': '_idioma_benigno.prefixo_casa'}, {'id': 'funcao:_impacto_escopo_interno_estrutural', 'escopo': 'autocriacao', 'tokens': ['_impacto_escopo_interno_estrutural'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 474, 'hash': '67a2cd019f8403bdfb3151ada8b96ec81b8c73f6e48f020a4436b5eed8c999b5', 'funcao': '_impacto_escopo_interno_estrutural'}, {'id': 'funcao:_impacto_liberado', 'escopo': 'autocriacao', 'tokens': ['_impacto_liberado'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 593, 'hash': '2f3ce47f39fa5a8b80c910f6a01708ea55864adbe4fca3910419b0a11b90b83a', 'funcao': '_impacto_liberado'}, {'id': 'funcao:_impacto_sensivel', 'escopo': 'autocriacao', 'tokens': ['_impacto_sensivel'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 9, 'hash': 'cd52c36675b789004cec5d9461ef2e4a538eda519987b96d7b46e6cf1e44168c', 'funcao': '_impacto_sensivel'}, {'id': 'funcao:_inteiro_valido', 'escopo': 'utilidades', 'tokens': ['_inteiro_valido'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 19, 'hash': 'db07261ae93df4b5d1dd87cf843dd7f5def8f55511c6c2d871ff6adf5bb03420', 'funcao': '_inteiro_valido'}, {'id': 'funcao:_iso_benigno', 'escopo': 'wake', 'tokens': ['_iso_benigno'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 46, 'hash': '5685555a802fb85f5916fffcea4a4f3954b8bc012c2c3ba1174be7d019509002', 'funcao': '_iso_benigno'}, {'id': 'funcao:_json_sem_chave_duplicada', 'escopo': 'identidade', 'tokens': ['_json_sem_chave_duplicada'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 76, 'hash': 'e2253b61da86e61efb4d918bc491796bfe1de23fea5d670655c8b35c21009a68', 'funcao': '_json_sem_chave_duplicada'}, {'id': 'funcao:_json_sem_chave_duplicada.constante', 'escopo': 'identidade', 'tokens': ['_json_sem_chave_duplicada.constante'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 12, 'hash': 'ea07249c9b898c0572b87660071155b981b44f4c1527475c6bdb34820f7d33e8', 'funcao': '_json_sem_chave_duplicada.constante'}, {'id': 'funcao:_json_sem_chave_duplicada.objeto', 'escopo': 'identidade', 'tokens': ['_json_sem_chave_duplicada.objeto'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 44, 'hash': 'd9ccd83ac7312912e03182e0d8fe584929788cf68db40d9449b8299732cf1032', 'funcao': '_json_sem_chave_duplicada.objeto'}, {'id': 'funcao:_leet_pessoa', 'escopo': 'identidade', 'tokens': ['_leet_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 82, 'hash': '8dd61f1a89754074cf64588be861f9cf7ea5d8d7c2d6a4260611e0b56b6193f8', 'funcao': '_leet_pessoa'}, {'id': 'funcao:_mesma_pessoa', 'escopo': 'identidade', 'tokens': ['_mesma_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 71, 'hash': '5526c87d73973f973ad9ddfa1ba1295c599eb87a33f27be97579c6260eed7c09', 'funcao': '_mesma_pessoa'}, {'id': 'funcao:_mesmo_sobrenome_completo', 'escopo': 'identidade', 'tokens': ['_mesmo_sobrenome_completo'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 298, 'hash': 'd1ea6f72a078bfd8ce6fb64ae7142401b6c0f204f906c5b5be2f1e5162cfd115', 'funcao': '_mesmo_sobrenome_completo'}, {'id': 'funcao:_motivo_trava_impacto', 'escopo': 'autocriacao', 'tokens': ['_motivo_trava_impacto'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 79, 'hash': '0bb605bb35a3530a508a2636237fc18e39a0e1b9e37163b1501ef7ca8c749ed0', 'funcao': '_motivo_trava_impacto'}, {'id': 'funcao:_negacao_expressa', 'escopo': 'wake', 'tokens': ['_negacao_expressa'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 54, 'hash': '47dcd41b535bf84a746c9a9ae951c39134a266701c9128395f031ce1984c353d', 'funcao': '_negacao_expressa'}, {'id': 'funcao:_nome_exibicao_pessoa', 'escopo': 'identidade', 'tokens': ['_nome_exibicao_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 141, 'hash': '2b204f86a94b1beac42b1e1556a1306e2a70f9dc2d0d95302abed4563107f08e', 'funcao': '_nome_exibicao_pessoa'}, {'id': 'funcao:_normalizar_chave', 'escopo': 'utilidades', 'tokens': ['_normalizar_chave'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 49, 'hash': '228784c040ac046f1411c69e9dda79397e7db78f11706cdf92a52a7f457b14c2', 'funcao': '_normalizar_chave'}, {'id': 'funcao:_normalizar_fonte', 'escopo': 'fontes', 'tokens': ['_normalizar_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 228, 'hash': '62427216496cb83a34e9a3f88591b1604c79386ea1939d7188a0f4192d989313', 'funcao': '_normalizar_fonte'}, {'id': 'funcao:_normalizar_frase_registro', 'escopo': 'identidade', 'tokens': ['_normalizar_frase_registro'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 154, 'hash': 'bfde048039dcadade577ea3856b6d9ecf736025a0390e442fe9f0f8e94892505', 'funcao': '_normalizar_frase_registro'}, {'id': 'funcao:_normalizar_id_registro', 'escopo': 'identidade', 'tokens': ['_normalizar_id_registro'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 53, 'hash': '06e6e7c779435e9fb43c17bbdc1557a9605336f279a8ae1566830f1159d7a3fd', 'funcao': '_normalizar_id_registro'}, {'id': 'funcao:_normalizar_identidade', 'escopo': 'fontes', 'tokens': ['_normalizar_identidade'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 100, 'hash': '696841df1aee62ba18b20fcf8e49886407a2b09b885f8d5747fe3ce9283ea2ce', 'funcao': '_normalizar_identidade'}, {'id': 'funcao:_normalizar_pessoa', 'escopo': 'identidade', 'tokens': ['_normalizar_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 74, 'hash': '10d73ff940db020d1fbcbd8b60a8431b2cc908d5caf0f397551dd69a76aec97a', 'funcao': '_normalizar_pessoa'}, {'id': 'funcao:_normalizar_tipo', 'escopo': 'utilidades', 'tokens': ['_normalizar_tipo'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 18, 'hash': '55425bc328740b83ab9af856ce0a2c1a6adc608e2414e8e0e07eb9460ebf88fa', 'funcao': '_normalizar_tipo'}, {'id': 'funcao:_numero_texto', 'escopo': 'wake', 'tokens': ['_numero_texto'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 121, 'hash': '5daad5c00c82bf9aa5d6b6217b4b597da4e1a28c80585d10a362545f9f405c39', 'funcao': '_numero_texto'}, {'id': 'funcao:_numero_valido', 'escopo': 'utilidades', 'tokens': ['_numero_valido'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 30, 'hash': 'cc0ea8590f3ea892c3f88f0b054fad08653255805d79737cc4d4a50398942b43', 'funcao': '_numero_valido'}, {'id': 'funcao:_objeto_qualificado_composicao', 'escopo': 'autocriacao', 'tokens': ['_objeto_qualificado_composicao'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 239, 'hash': '6f9015b9f473050bdaf9e4b33ef576295d0f9628f669cf5c8e694005deab17f5', 'funcao': '_objeto_qualificado_composicao'}, {'id': 'funcao:_objeto_qualificado_interno', 'escopo': 'autocriacao', 'tokens': ['_objeto_qualificado_interno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 118, 'hash': 'ce12d1e862b79ee13fd011e1779bc838691ed9a20c4093956ac6f8122beca491', 'funcao': '_objeto_qualificado_interno'}, {'id': 'funcao:_par_destrutivo_impacto', 'escopo': 'autocriacao', 'tokens': ['_par_destrutivo_impacto'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 64, 'hash': '6657322f4776acb887cca2de4aefcc45a0cb6919c70ff32f3d6f1fddc9858769', 'funcao': '_par_destrutivo_impacto'}, {'id': 'funcao:_parses_sobrenome_completo', 'escopo': 'identidade', 'tokens': ['_parses_sobrenome_completo'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 93, 'hash': '882adb0e1651dd6e9d34f142ba582847938c08cd6f64c03ff03170561ed14087', 'funcao': '_parses_sobrenome_completo'}, {'id': 'funcao:_pode_promover_modelo', 'escopo': 'autocriacao', 'tokens': ['_pode_promover_modelo'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 48, 'hash': 'bb7fc3902d2695ab2aea440b3ef98fc719b081875b8c4f96329b4a2cc6ecdfae', 'funcao': '_pode_promover_modelo'}, {'id': 'funcao:_processar_eventos_modelo', 'escopo': 'wake', 'tokens': ['_processar_eventos_modelo'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 703, 'hash': '8d38fac44ae0c9e6c466bbbaee464b09a14cff915c71d3218b2f0890869d2ddf', 'funcao': '_processar_eventos_modelo'}, {'id': 'funcao:_produto_fonte_plausivel', 'escopo': 'fontes', 'tokens': ['_produto_fonte_plausivel'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 189, 'hash': 'f746e9a720d824d1ef7bcab2585f0175542c32fca966c1ff5b43811d68072dbe', 'funcao': '_produto_fonte_plausivel'}, {'id': 'funcao:_qualidade_aprovado_modelo', 'escopo': 'qualidade', 'tokens': ['_qualidade_aprovado_modelo'], 'dono': 'Kael coordena, Thomas decide qualidade e desejo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia qualidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#qualidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia qualidade.', 'contagem': 249, 'hash': 'b6fa91aeba9379219ba7a50cc8dfd0a3e2b0133b1d105cf943be117162f7d70a', 'funcao': '_qualidade_aprovado_modelo'}, {'id': 'funcao:_raiz_aumentativo', 'escopo': 'identidade', 'tokens': ['_raiz_aumentativo'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 63, 'hash': 'fde6e2d2b1539dbeb0f29178bab2aa85f36d66b6e93cbead3218513ebaf005f7', 'funcao': '_raiz_aumentativo'}, {'id': 'funcao:_raiz_diminutivo', 'escopo': 'identidade', 'tokens': ['_raiz_diminutivo'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 57, 'hash': '6da0674637e48017c5761e1b590cf9d41b3605a58504bb41223fabe4138cfa6b', 'funcao': '_raiz_diminutivo'}, {'id': 'funcao:_regiao_br_benigna', 'escopo': 'wake', 'tokens': ['_regiao_br_benigna'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 69, 'hash': '49eca91e286c814b4be1bb0aafae662be1c16ca4ec93395c046852bc4163e388', 'funcao': '_regiao_br_benigna'}, {'id': 'funcao:_registro_excecoes_gerado', 'escopo': 'registro', 'tokens': ['_registro_excecoes_gerado'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 325, 'hash': 'c4023d43d8483ab4c9d073cc0f0a08d1ac9ddcfa955f65efbc359f5b34d56999', 'funcao': '_registro_excecoes_gerado'}, {'id': 'funcao:_registro_excecoes_gerado.campos_familia', 'escopo': 'registro', 'tokens': ['_registro_excecoes_gerado.campos_familia'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 60, 'hash': 'a368de9bef0563250b49b3673f5a98458d0e6949b32eb12b3c21cb1f645ff536', 'funcao': '_registro_excecoes_gerado.campos_familia'}, {'id': 'funcao:_registro_excecoes_script', 'escopo': 'registro', 'tokens': ['_registro_excecoes_script'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 153, 'hash': '3b1a7a03e2d358ecdc3319bcff8f159929e1b2ef8cc3ca3d69de7445129a6072', 'funcao': '_registro_excecoes_script'}, {'id': 'funcao:_registro_local_ids', 'escopo': 'identidade', 'tokens': ['_registro_local_ids'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 942, 'hash': 'be154cfdb9b6f4edeec36f103415b8ee340b2d40b90ec9ed06616d3f278ced5c', 'funcao': '_registro_local_ids'}, {'id': 'funcao:_registro_prova_fonte_valido', 'escopo': 'fontes', 'tokens': ['_registro_prova_fonte_valido'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 144, 'hash': '1360541cb4c15d14a4dedc0219de6d8df9214f32a97e457b278d6c7d913ed4a6', 'funcao': '_registro_prova_fonte_valido'}, {'id': 'funcao:_relacao_morfologica', 'escopo': 'identidade', 'tokens': ['_relacao_morfologica'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 285, 'hash': 'cf0882167379a02b7239b53a6dadbaa0c6ad62b3490d4f341e9311bcf13c86b8', 'funcao': '_relacao_morfologica'}, {'id': 'funcao:_relacao_token_pessoa', 'escopo': 'identidade', 'tokens': ['_relacao_token_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 240, 'hash': '78e2ae898fd014fd6d121810f3b6d49a005f00518f4e7d5255c1dcce06fb04c4', 'funcao': '_relacao_token_pessoa'}, {'id': 'funcao:_script_autocriacao', 'escopo': 'autocriacao', 'tokens': ['_script_autocriacao'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 550, 'hash': '223bb1830ca0dbdccff2e3194a392539a631f4cde9ffdac9e78b1c04501925d0', 'funcao': '_script_autocriacao'}, {'id': 'funcao:_script_qualidade', 'escopo': 'qualidade', 'tokens': ['_script_qualidade'], 'dono': 'Kael coordena, Thomas decide qualidade e desejo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia qualidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#qualidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia qualidade.', 'contagem': 24, 'hash': '23d19bace87e7708f773c0ec4886999f6e0ae07ad43262a79140071dcbe04870', 'funcao': '_script_qualidade'}, {'id': 'funcao:_script_wake', 'escopo': 'wake', 'tokens': ['_script_wake'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 475, 'hash': '03d3b006c749244dca335c5fdb0f32b9c58766c2f407e94283d016b3558bfd4a', 'funcao': '_script_wake'}, {'id': 'funcao:_segmentar_fonte', 'escopo': 'fontes', 'tokens': ['_segmentar_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 216, 'hash': '2822ea52f38ac5acac144d1f89826b4e736ace713654efa22aa971d505cf8e6c', 'funcao': '_segmentar_fonte'}, {'id': 'funcao:_segmentar_fonte.buscar', 'escopo': 'fontes', 'tokens': ['_segmentar_fonte.buscar'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 147, 'hash': '93a9f5a121c5720425284ee16e861379cdc781651001e0061300bb7434b5ff17', 'funcao': '_segmentar_fonte.buscar'}, {'id': 'funcao:_segmentos_impacto', 'escopo': 'autocriacao', 'tokens': ['_segmentos_impacto'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 159, 'hash': '2d544b989674ccb24285ec661611120409b366b4104886a06cbc34e80d80d4c1', 'funcao': '_segmentos_impacto'}, {'id': 'funcao:_sem_acento', 'escopo': 'utilidades', 'tokens': ['_sem_acento'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 992, 'hash': '3a623a6d64dda99a87a65668cc341fe4fb78d5327a4f6d6df040a312868db1a2', 'funcao': '_sem_acento'}, {'id': 'funcao:_sem_travessao', 'escopo': 'utilidades', 'tokens': ['_sem_travessao'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 73, 'hash': '75a9e0e4a182eb5b49465d4e78f80ae2f633d427cda397965bdf6b9d210676b3', 'funcao': '_sem_travessao'}, {'id': 'funcao:_sinal_grave_evento', 'escopo': 'wake', 'tokens': ['_sinal_grave_evento'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 713, 'hash': '3b5d40961309259254723b3fe677193873e5ac1d788de805758dbb731b045c47', 'funcao': '_sinal_grave_evento'}, {'id': 'funcao:_sinal_grave_plantao', 'escopo': 'plantao', 'tokens': ['_sinal_grave_plantao'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao.', 'contagem': 711, 'hash': '9a20e4b0b9bcb14ad451a61ad9d27da2817854e86ff6ba0c6f7341c1313a4277', 'funcao': '_sinal_grave_plantao'}, {'id': 'funcao:_singular', 'escopo': 'utilidades', 'tokens': ['_singular'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 171, 'hash': 'b04ae2420f3b67d5cf76f3eed729da17e83de327eaf01dc133c82bb1b7925d16', 'funcao': '_singular'}, {'id': 'funcao:_slug', 'escopo': 'utilidades', 'tokens': ['_slug'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 42, 'hash': '19e294ad19db2f440dc6e95cd965f70ef34f5b016fcbf152ae1259650f649679', 'funcao': '_slug'}, {'id': 'funcao:_sobrenome_canonico', 'escopo': 'identidade', 'tokens': ['_sobrenome_canonico'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 30, 'hash': '72e3728a7bf7d3dce1dd4060db63ea7576a7caece18c7a46ca8c394f39d5a555', 'funcao': '_sobrenome_canonico'}, {'id': 'funcao:_sobrenome_completo_distinto', 'escopo': 'identidade', 'tokens': ['_sobrenome_completo_distinto'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 599, 'hash': '13fa498dcac12eaddd53e59c651b3577616444c9cb8f772cfe7902b6ed785c33', 'funcao': '_sobrenome_completo_distinto'}, {'id': 'funcao:_sobrenome_relacionado', 'escopo': 'identidade', 'tokens': ['_sobrenome_relacionado'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 254, 'hash': 'a50f3b89e004da58f328969fd05d1487f9e886a74b5ccd5492412ed81c62d778', 'funcao': '_sobrenome_relacionado'}, {'id': 'funcao:_sobrenome_relacionado_base', 'escopo': 'identidade', 'tokens': ['_sobrenome_relacionado_base'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 1298, 'hash': 'd2c23d2f342a6dd36522ca712154983eb5296a81648c1c2715c5ff268e4ad680', 'funcao': '_sobrenome_relacionado_base'}, {'id': 'funcao:_sobrenomes_nome', 'escopo': 'identidade', 'tokens': ['_sobrenomes_nome'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 110, 'hash': 'dcd6024a7adbc888a2f1563ece9a66a14d9b5954fb398e105a27d57a6c205b28', 'funcao': '_sobrenomes_nome'}, {'id': 'funcao:_status_negado_texto', 'escopo': 'wake', 'tokens': ['_status_negado_texto'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 135, 'hash': '251dbb4e85494201cdb6ecfe5ccfb7ebca147c1384547f5537a2f767e1c637cd', 'funcao': '_status_negado_texto'}, {'id': 'funcao:_taxa_falso_positivo', 'escopo': 'medicao', 'tokens': ['_taxa_falso_positivo'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia medicao.', 'contagem': 45, 'hash': '8f03d8a60c0fa93130ee0d7212c0320d4b9311cf7772e160632d5a277e343eba', 'funcao': '_taxa_falso_positivo'}, {'id': 'funcao:_teste_gerado', 'escopo': 'gerador', 'tokens': ['_teste_gerado'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 7, 'hash': 'd2a2417f4f4e040ac34b12e74d97bfc5c39aaf5929b5d26bd1e136b37366b711', 'funcao': '_teste_gerado'}, {'id': 'funcao:_texto_aprovacao_permitido', 'escopo': 'identidade', 'tokens': ['_texto_aprovacao_permitido'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 79, 'hash': '554f9d581e6aac048620df4f262bef1e99d69bcf4f12cd59cc6903aad1448980', 'funcao': '_texto_aprovacao_permitido'}, {'id': 'funcao:_texto_negacao_aprovacao', 'escopo': 'identidade', 'tokens': ['_texto_negacao_aprovacao'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 19, 'hash': 'c50120df282e7565ed542e09cfba97c7dd5d95226bc32819a0ec68dfd0d4760a', 'funcao': '_texto_negacao_aprovacao'}, {'id': 'funcao:_texto_valido', 'escopo': 'utilidades', 'tokens': ['_texto_valido'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 18, 'hash': '67cde9bdfce1fdf4a3570ac27891de9d2fa797da612f41bb5f8408bb935565a2', 'funcao': '_texto_valido'}, {'id': 'funcao:_tipo_importante_wake', 'escopo': 'wake', 'tokens': ['_tipo_importante_wake'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 122, 'hash': '3f2d22fd5278bb79c65771d853e0975ab01c318aca10c3242136e8378faf1525', 'funcao': '_tipo_importante_wake'}, {'id': 'funcao:_tipo_rotina_benigno', 'escopo': 'wake', 'tokens': ['_tipo_rotina_benigno'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 218, 'hash': '3cb8efc1d8cc903ef26fd12afef43360433f829df6472e337f6ec6c4ca37cfdd', 'funcao': '_tipo_rotina_benigno'}, {'id': 'funcao:_tipo_silencio_provado', 'escopo': 'wake', 'tokens': ['_tipo_silencio_provado'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 104, 'hash': '673ae851fe4ff17187340c4bc51f1395568c9bf9dda2a41bf32529dfe02e3b92', 'funcao': '_tipo_silencio_provado'}, {'id': 'funcao:_token_pessoa_casa', 'escopo': 'identidade', 'tokens': ['_token_pessoa_casa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 8, 'hash': 'ca611d42f4ac4ba8f58a5893d3e630a7d0ba3c1db9d3880949276e8f34430f0f', 'funcao': '_token_pessoa_casa'}, {'id': 'funcao:_tokens_canonicos', 'escopo': 'wake', 'tokens': ['_tokens_canonicos'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 49, 'hash': 'aba8e31e427423af35a88d2b0a1c4ddd8503e0f4b35961f84f0033362c18ad87', 'funcao': '_tokens_canonicos'}, {'id': 'funcao:_tokens_casam_pessoa', 'escopo': 'identidade', 'tokens': ['_tokens_casam_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 341, 'hash': '5439b30ab6738c174676fceeaffee371fc433a8766819100254ea35e3bdc2e7d', 'funcao': '_tokens_casam_pessoa'}, {'id': 'funcao:_tokens_casam_pessoa.casa', 'escopo': 'identidade', 'tokens': ['_tokens_casam_pessoa.casa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 77, 'hash': '10622c9f4b65c26b22aca8ef0656c7c7564d6f924d5b33bd3a106c62201d3907', 'funcao': '_tokens_casam_pessoa.casa'}, {'id': 'funcao:_tokens_email_pessoa', 'escopo': 'identidade', 'tokens': ['_tokens_email_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 131, 'hash': '7f4c41b7b3034e2c3f752e4e546f4e931564a8a04c50c8f952ec02148ec65386', 'funcao': '_tokens_email_pessoa'}, {'id': 'funcao:_tokens_excecoes', 'escopo': 'registro', 'tokens': ['_tokens_excecoes'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 82, 'hash': 'efc3a5efb1df309e796d80f9ffb6e87477a0415e35e68c006aa1ffc348ce5013', 'funcao': '_tokens_excecoes'}, {'id': 'funcao:_tokens_fonte', 'escopo': 'fontes', 'tokens': ['_tokens_fonte'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 220, 'hash': '9fc6609d39a0c1302f3650e351dd545de2decae52cef8421da945a3e98f198aa', 'funcao': '_tokens_fonte'}, {'id': 'funcao:_tokens_fonte_limpos', 'escopo': 'fontes', 'tokens': ['_tokens_fonte_limpos'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 67, 'hash': '9c01ac9bd71c4f2ac20420a5bd964304c0710df0f21e21e1320e475ba91d5874', 'funcao': '_tokens_fonte_limpos'}, {'id': 'funcao:_tokens_pessoa', 'escopo': 'identidade', 'tokens': ['_tokens_pessoa'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 450, 'hash': 'e37a84b3a61cbc3de18f856e9c319ef3471a697697554100bd94a059c20bf63f', 'funcao': '_tokens_pessoa'}, {'id': 'funcao:_tokens_sem_grave_negado', 'escopo': 'wake', 'tokens': ['_tokens_sem_grave_negado'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 159, 'hash': '27435a88119125dc7a786fe52096e7134874507409aefff65e0d219e33809e4f', 'funcao': '_tokens_sem_grave_negado'}, {'id': 'funcao:_truncamento_sobrenome', 'escopo': 'identidade', 'tokens': ['_truncamento_sobrenome'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade.', 'contagem': 87, 'hash': '364377eb7ff46706e224eff99d66b4fdc16b350731add06983c73bb5db866ad2', 'funcao': '_truncamento_sobrenome'}, {'id': 'funcao:_v17_base_rotina_desconhecida', 'escopo': 'wake+contorno+gerado', 'tokens': ['_v17_base_rotina_desconhecida'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake+contorno+gerado.', 'contagem': 73, 'hash': '3f28c41e6927724567a53c3446354b8a6071b7c727b5a9021fcd8b23079ddc72', 'funcao': '_v17_base_rotina_desconhecida'}, {'id': 'funcao:_v17_conteudo_grave_desconhecido', 'escopo': 'plantao+wake+contorno+gerado', 'tokens': ['_v17_conteudo_grave_desconhecido'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao+wake+contorno+gerado.', 'contagem': 803, 'hash': 'a13746c4ea6a42f980ac9c067ae2dec4c320fad428a0eba9c5cf90a7c15bbcd8', 'funcao': '_v17_conteudo_grave_desconhecido'}, {'id': 'funcao:_v17_diminutivo_ortografico_relaciona', 'escopo': 'identidade+gerado', 'tokens': ['_v17_diminutivo_ortografico_relaciona'], 'dono': 'Kael coordena, Thomas decide identidade', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia identidade+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#identidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia identidade+gerado.', 'contagem': 431, 'hash': 'dac1914dfc4ec4e13557697767e1488d5e7167a596823e49c259159660a2a196', 'funcao': '_v17_diminutivo_ortografico_relaciona'}, {'id': 'funcao:_v17_forma_verbal', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_v17_forma_verbal'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 163, 'hash': 'ac29452452fcc6e0b99bb3a9847801237a7843ff34b6217e3988c2e22e511ce9', 'funcao': '_v17_forma_verbal'}, {'id': 'funcao:_v17_frase_acao_idioma', 'escopo': 'wake+contorno+gerado', 'tokens': ['_v17_frase_acao_idioma'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake+contorno+gerado.', 'contagem': 246, 'hash': '569fad4c352cb6a765da8e48bdeadd785f67596cd6cece34670ff479165c9431', 'funcao': '_v17_frase_acao_idioma'}, {'id': 'funcao:_v17_impacto_decisao', 'escopo': 'autocriacao+gerado', 'tokens': ['_v17_impacto_decisao'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+gerado.', 'contagem': 1543, 'hash': '17911243f4f0da5b29497d51708ec46a82eafdecfe0c4bde588058fd098137c5', 'funcao': '_v17_impacto_decisao'}, {'id': 'funcao:_v17_infinitivos_candidatos', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_v17_infinitivos_candidatos'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 262, 'hash': '463e291f4385a4a7966bf8822930e06afba17b3461e5fe54a70840e98b3c77a9', 'funcao': '_v17_infinitivos_candidatos'}, {'id': 'funcao:_v17_nome_acao_desconhecido', 'escopo': 'plantao+wake+contorno+gerado', 'tokens': ['_v17_nome_acao_desconhecido'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao+wake+contorno+gerado.', 'contagem': 139, 'hash': '9b91827c63f825a1fcfa434c574860e04e09aafda03ed57f0a5723f18d66c038', 'funcao': '_v17_nome_acao_desconhecido'}, {'id': 'funcao:_v17_tokens_brutos', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_v17_tokens_brutos'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 57, 'hash': 'c668ecad918a3a3e2bf21d8892a17a070773b8fd642b531261b61e8d2411a269', 'funcao': '_v17_tokens_brutos'}, {'id': 'funcao:_v17_verbo_benigno', 'escopo': 'autocriacao+plantao+wake+contorno+gerado', 'tokens': ['_v17_verbo_benigno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+plantao+wake+contorno+gerado.', 'contagem': 13, 'hash': 'c9a47d301453c6eaf3f00b7da54a298173623a3dc31a5bbac5842de144c38497', 'funcao': '_v17_verbo_benigno'}, {'id': 'funcao:_v19_ausencia_recurso', 'escopo': 'plantao+wake+contorno+gerado', 'tokens': ['_v19_ausencia_recurso'], 'dono': 'Kael coordena, Thomas decide dono e substituto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia plantao+wake+contorno+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#plantao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia plantao+wake+contorno+gerado.', 'contagem': 142, 'hash': '1acac1d951162a11b03a3cbdb2affe66b1d0db2cf40738a8a5373e5b25c12c4e', 'funcao': '_v19_ausencia_recurso'}, {'id': 'funcao:_v19_objeto_sensivel_categoria', 'escopo': 'autocriacao+gerado', 'tokens': ['_v19_objeto_sensivel_categoria'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao+gerado, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao+gerado.', 'contagem': 322, 'hash': '1213e851ea1725327fd3365195117d2fc4ac4a8fee2762d7048f1aa1e758a24b', 'funcao': '_v19_objeto_sensivel_categoria'}, {'id': 'funcao:_valor_numerico', 'escopo': 'wake', 'tokens': ['_valor_numerico'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 18, 'hash': 'f0d42f67a23e82a57f5f558f2ec8ef5c167f44edcdb0667351bbbe7a707e75c8', 'funcao': '_valor_numerico'}, {'id': 'funcao:_varredura_codigo_liberador', 'escopo': 'registro', 'tokens': ['_varredura_codigo_liberador'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 1459, 'hash': 'a93ee47d8f3434656cd4fa27dec592ecbd3a1cf3d681ac259d35fcca64899b7e', 'funcao': '_varredura_codigo_liberador'}, {'id': 'funcao:_varredura_codigo_liberador.visitar', 'escopo': 'registro', 'tokens': ['_varredura_codigo_liberador.visitar'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia registro, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#registro', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia registro.', 'contagem': 189, 'hash': '651e4b092c9769c7e2fe1ec055a960f2738d904bfbb6397372ef5bb0c559b144', 'funcao': '_varredura_codigo_liberador.visitar'}, {'id': 'funcao:_versao_benigna', 'escopo': 'wake', 'tokens': ['_versao_benigna'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 50, 'hash': 'a3a670b813238b8dba43a823e37a7c1bcb907db16c60dfb86465f90040108342', 'funcao': '_versao_benigna'}, {'id': 'funcao:_versao_tuple', 'escopo': 'utilidades', 'tokens': ['_versao_tuple'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia utilidades, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#utilidades', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia utilidades.', 'contagem': 35, 'hash': '78bd82630ddd60baef7367b4ff71f9605ab7640ef92568398b04e1924afee248', 'funcao': '_versao_tuple'}, {'id': 'funcao:aplicar_migracao_em_copia', 'escopo': 'migracao', 'tokens': ['aplicar_migracao_em_copia'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 743, 'hash': '8fb9b42677568b90d42335febf062889aa0d2915213d53d31dc660d0308ba92d', 'funcao': 'aplicar_migracao_em_copia'}, {'id': 'funcao:avaliar_piloto', 'escopo': 'piloto', 'tokens': ['avaliar_piloto'], 'dono': 'Kael coordena, Thomas decide piloto e gasto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia piloto, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#piloto', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia piloto.', 'contagem': 384, 'hash': '405b4557aa2c8119ad6ceabb48540201e33eefa4c86bb2bb849ef4b50c4a1c9d', 'funcao': 'avaliar_piloto'}, {'id': 'funcao:catalogo_adaptadores', 'escopo': 'adaptadores', 'tokens': ['catalogo_adaptadores'], 'dono': 'Kael coordena, Thomas aprova conta real', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia adaptadores, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#adaptadores', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia adaptadores.', 'contagem': 70, 'hash': '44cc15c144f4013e5d8a3db5d0e6a7976495ca88896217d7f461a43d534b1423', 'funcao': 'catalogo_adaptadores'}, {'id': 'funcao:compatibilidade_trafego', 'escopo': 'migracao', 'tokens': ['compatibilidade_trafego'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 207, 'hash': '3590d6bf530b5f27c5496aa2df40d45cbb33df9da7b6d2c21d49aaf9b9ce4d5f', 'funcao': 'compatibilidade_trafego'}, {'id': 'funcao:conferir_identidade', 'escopo': 'fontes', 'tokens': ['conferir_identidade'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 442, 'hash': 'a31fe2a4a26ce3ee60d0b3a5c1579c4747bd10fc57d3b003f58dfb5cc29cc884', 'funcao': 'conferir_identidade'}, {'id': 'funcao:gate_qualidade', 'escopo': 'qualidade', 'tokens': ['gate_qualidade'], 'dono': 'Kael coordena, Thomas decide qualidade e desejo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia qualidade, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#qualidade', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia qualidade.', 'contagem': 347, 'hash': '1dcb8cc5463fe949eaa144cc47296cc8ebae8cf5d5959d6176ec7626a61a8a8a', 'funcao': 'gate_qualidade'}, {'id': 'funcao:gerar_agente', 'escopo': 'gerador', 'tokens': ['gerar_agente'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 649, 'hash': '1973da826079296d7b6bcf3e3eeaf45ec0d902898a86998123e504103974a2e8', 'funcao': 'gerar_agente'}, {'id': 'funcao:gerar_agente.escrever', 'escopo': 'gerador', 'tokens': ['gerar_agente.escrever'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 51, 'hash': '368d98a23a296d5e3d4cf06d2bdb07badcd1273586093564df604c42b85722c2', 'funcao': 'gerar_agente.escrever'}, {'id': 'funcao:manifesto_base', 'escopo': 'gerador', 'tokens': ['manifesto_base'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia gerador, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#gerador', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia gerador.', 'contagem': 453, 'hash': '14d9b141213945d9c196b820fe562ac0bb3ca79df8dcdc8e08c83edec1153fc7', 'funcao': 'manifesto_base'}, {'id': 'funcao:medir_falso_positivo', 'escopo': 'medicao', 'tokens': ['medir_falso_positivo'], 'dono': 'Kael coordena, Thomas decide criterio de pronto', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia medicao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#medicao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia medicao.', 'contagem': 395, 'hash': '953ef4cc1a1902a347ef3bb3714a1f2f9e43836e1f23e8f59ff66dde9615ce47', 'funcao': 'medir_falso_positivo'}, {'id': 'funcao:medir_falso_positivo.autocriacao_trava', 'escopo': 'autocriacao', 'tokens': ['medir_falso_positivo.autocriacao_trava'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia autocriacao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#autocriacao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia autocriacao.', 'contagem': 8, 'hash': 'f765d20bda6aa4d9f0a39aa17221fe0bc70f74411788ed2e5b77298dace87532', 'funcao': 'medir_falso_positivo.autocriacao_trava'}, {'id': 'funcao:medir_falso_positivo.contorno_trava', 'escopo': 'contorno', 'tokens': ['medir_falso_positivo.contorno_trava'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 48, 'hash': 'd0bcb912b3736dcbd93d88af0e936fb6f3a0db6ddda6bb273b8eb7a1d7b8d11d', 'funcao': 'medir_falso_positivo.contorno_trava'}, {'id': 'funcao:medir_falso_positivo.fonte_barra', 'escopo': 'fontes', 'tokens': ['medir_falso_positivo.fonte_barra'], 'dono': 'Kael coordena, Thomas decide identidade divergente', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia fontes, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#fontes', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia fontes.', 'contagem': 79, 'hash': '0e2f4a39a57b40c121510e2471853b025f3d9f535b4236a6bf483c65fd91c07d', 'funcao': 'medir_falso_positivo.fonte_barra'}, {'id': 'funcao:medir_falso_positivo.wake_acorda', 'escopo': 'wake', 'tokens': ['medir_falso_positivo.wake_acorda'], 'dono': 'Kael coordena, Thomas aprova chamador e custo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia wake, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#wake', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia wake.', 'contagem': 33, 'hash': '433e3e8fe301c079ebfb8ad641a7050f2218d38f2047c18e8f96b680e4bdc21f', 'funcao': 'medir_falso_positivo.wake_acorda'}, {'id': 'funcao:plano_contorno', 'escopo': 'contorno', 'tokens': ['plano_contorno'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 914, 'hash': '6d8f2577c89748ea3d47efbde4e9b1dd0c01982fe2455166e79d80ff46362c3e', 'funcao': 'plano_contorno'}, {'id': 'funcao:plano_contorno.candidatar', 'escopo': 'contorno', 'tokens': ['plano_contorno.candidatar'], 'dono': 'Kael coordena, Thomas aprova o que muda o mundo', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia contorno, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#contorno', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia contorno.', 'contagem': 14, 'hash': 'f222cd42c9588b50d0688774cae35e403f9a7b43dd78e128cd711a8fd42055be', 'funcao': 'plano_contorno.candidatar'}, {'id': 'funcao:plano_migracao', 'escopo': 'migracao', 'tokens': ['plano_migracao'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 60, 'hash': 'e85182b4475633ebe346e27191afb621a2fa7dc8262f76171ff45d4809de60aa', 'funcao': 'plano_migracao'}, {'id': 'funcao:rollback_migracao', 'escopo': 'migracao', 'tokens': ['rollback_migracao'], 'dono': 'Kael coordena, Thomas aprova migracao e rollback', 'prova': 'varredura AST do codigo inteiro e ancora aprovada da familia migracao, volta 18, falso positivo medido por familia', 'teste': 'maos-p0/tests/test_volta19_auditor_2026_12_18.py#migracao', 'registro': 'LISTA-MESTRA-VOLTA19-AUDITOR-2026-12-18.md', 'tipo': 'regra', 'origem': 'varredura', 'motivo': 'funcao classificada por escopo igual ao uso real, corpo inteiro com condicao, retorno, limiar numerico e regex no hash da varredura Familia migracao.', 'contagem': 162, 'hash': '900c2f4836818d30642af5667b9e937cd71625981b9fc64a1f71ebfb640fae03', 'funcao': 'rollback_migracao'}])
import hashlib as _hashlib_registro
import json as _json_registro
_HASH_TOTAL_REGISTRO = 'aa9ce62fc5f62dc514b6938be507a6338cfb577c2ee078eae8318351998126d5'
def conferir_registro_excecoes():
    itens = [{campo: entrada.get(campo) for campo in (
        'id', 'escopo', 'tipo', 'contagem', 'hash',
        'motivo', 'prova', 'teste', 'registro')}
        for entrada in EXCECOES_PROVADAS]
    bruto = _json_registro.dumps(sorted(
        _json_registro.dumps(item, sort_keys=True)
        for item in itens), ensure_ascii=False)
    hash_total = _hashlib_registro.sha256(
        bruto.encode()).hexdigest()
    provas = {e.get('prova') for e in EXCECOES_PROVADAS}
    motivos = {e.get('motivo') for e in EXCECOES_PROVADAS}
    testes = {e.get('teste') for e in EXCECOES_PROVADAS}
    ok = (hash_total == _HASH_TOTAL_REGISTRO
          and len(provas) > 1 and len(motivos) > 1
          and len(testes) > 1)
    return {'ok': ok, 'total': len(EXCECOES_PROVADAS),
            'hash_total': hash_total,
            'provas_distintas': len(provas),
            'motivos_distintos': len(motivos),
            'testes_distintos': len(testes)}
_conferir_registro_excecoes = conferir_registro_excecoes
def _sem_acento(texto):
    """Sem acento e sem homoglifo de qualquer alfabeto disfarcado.

    Maria com a cirilico, Souza com o cirilico, Joao com alfa grego,
    Sօuza com o armenio, Souzɑ com alfa latino, Souza com o georgiano,
    copta, cherokee, Ƨouza e ꓢouza e email com letra de outro alfabeto no local ou
    no dominio normalizam para a mesma grafia latina antes de qualquer
    comparacao de identidade, aprovacao, wake, contorno ou fonte.
    Homoglifo nao cria pessoa, email ou fonte nova. Alfabeto novo nao
    e excecao: cirilico, grego, armenio, georgiano, copta, cherokee,
    latino estendido, IPA e letra pequena capital caem na mesma letra.
    """
    confusiveis = {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u043a": "k",
        "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
        "\u0455": "s", "\u0456": "i", "\u0458": "j", "\u04bb": "h",
        "\u0501": "d", "\u051d": "w", "\u051b": "q", "\u0475": "v",
        "\u0433": "r", "\u0434": "d", "\u0437": "3", "\u043b": "n",
        "\u043f": "n", "\u0444": "o", "\u0446": "u", "\u0447": "4",
        "\u0448": "w", "\u0449": "w", "\u044a": "b", "\u044b": "b",
        "\u044c": "b", "\u044d": "e", "\u044e": "io", "\u044f": "r",
        "\u0454": "e", "\u0457": "i", "\u0491": "r", "\u04ae": "y",
        "\u04b1": "y", "\u04b3": "y", "\u04e9": "o", "\u04bb": "h",
        "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
        "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
        "\u0421": "C", "\u0422": "T", "\u0425": "X", "\u0405": "S",
        "\u0406": "I", "\u0408": "J", "\u04ba": "H", "\u0413": "R",
        "\u0414": "D", "\u0417": "3", "\u041b": "N", "\u041f": "N",
        "\u0424": "O", "\u0426": "U", "\u0427": "4", "\u0428": "W",
        "\u0429": "W", "\u042a": "B", "\u042b": "B", "\u042c": "B",
        "\u042d": "E", "\u042e": "IO", "\u042f": "R", "\u0404": "E",
        "\u0407": "I", "\u0490": "R",
        "\u03b1": "a", "\u03b2": "b", "\u03b5": "e", "\u03b7": "n",
        "\u03b9": "i", "\u03ba": "k", "\u03bc": "u", "\u03bd": "v",
        "\u03bf": "o", "\u03c1": "p", "\u03c4": "t", "\u03c5": "u",
        "\u03c7": "x", "\u03c9": "w", "\u03b3": "y", "\u03b6": "z",
        "\u03b8": "o", "\u03bb": "n", "\u03be": "e", "\u03c0": "n",
        "\u03c3": "o", "\u03c6": "o", "\u03c8": "y",
        "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0397": "H",
        "\u0399": "I", "\u039a": "K", "\u039c": "M", "\u039d": "N",
        "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a7": "X",
        "\u0396": "Z", "\u03a5": "Y", "\u0393": "Y", "\u0398": "O",
        "\u039b": "N", "\u039e": "E", "\u03a0": "N", "\u03a3": "O",
        "\u03a6": "O", "\u03a8": "Y", "\u03a9": "W",
        # Armenio: S\u0585uza com o armenio e Souza, nao sobrenome novo.
        "\u0561": "a", "\u0562": "b", "\u0563": "g", "\u0564": "d",
        "\u0565": "e", "\u0566": "z", "\u0567": "e", "\u0568": "e",
        "\u0569": "t", "\u056a": "j", "\u056b": "i", "\u056c": "l",
        "\u056d": "x", "\u056e": "c", "\u056f": "k", "\u0570": "h",
        "\u0571": "j", "\u0572": "g", "\u0573": "c", "\u0574": "m",
        "\u0575": "y", "\u0576": "n", "\u0577": "s", "\u0578": "o",
        "\u0579": "c", "\u057a": "p", "\u057b": "j", "\u057c": "r",
        "\u057d": "s", "\u057e": "v", "\u057f": "t", "\u0580": "r",
        "\u0581": "c", "\u0582": "u", "\u0583": "p", "\u0584": "k",
        "\u0585": "o", "\u0586": "f",
        "\u0531": "A", "\u0532": "B", "\u0533": "G", "\u0534": "D",
        "\u0535": "E", "\u0536": "Z", "\u0537": "E", "\u0538": "E",
        "\u0539": "T", "\u053a": "J", "\u053b": "I", "\u053c": "L",
        "\u053d": "X", "\u053e": "C", "\u053f": "K", "\u0540": "H",
        "\u0541": "J", "\u0542": "G", "\u0543": "C", "\u0544": "M",
        "\u0545": "Y", "\u0546": "N", "\u0547": "S", "\u0548": "O",
        "\u0549": "C", "\u054a": "P", "\u054b": "J", "\u054c": "R",
        "\u054d": "S", "\u054e": "V", "\u054f": "T", "\u0550": "R",
        "\u0551": "C", "\u0552": "U", "\u0553": "P", "\u0554": "K",
        "\u0555": "O", "\u0556": "F",
        # Georgiano.
        "\u10d0": "a", "\u10d1": "b", "\u10d2": "g", "\u10d3": "d",
        "\u10d4": "e", "\u10d5": "v", "\u10d6": "z", "\u10d7": "t",
        "\u10d8": "i", "\u10d9": "k", "\u10da": "l", "\u10db": "m",
        "\u10dc": "n", "\u10dd": "o", "\u10de": "p", "\u10df": "j",
        "\u10e0": "r", "\u10e1": "s", "\u10e2": "t", "\u10e3": "u",
        "\u10e4": "f", "\u10e5": "k", "\u10e6": "g", "\u10e7": "q",
        "\u10e8": "s", "\u10e9": "c", "\u10ea": "c", "\u10eb": "j",
        "\u10ec": "c", "\u10ed": "c", "\u10ee": "x", "\u10ef": "j",
        "\u10f0": "h",
        # Copta.
        "\u2c81": "a", "\u2c83": "b", "\u2c85": "g", "\u2c87": "d",
        "\u2c89": "e", "\u2c8b": "s", "\u2c8d": "z", "\u2c8f": "e",
        "\u2c91": "t", "\u2c93": "i", "\u2c95": "k", "\u2c97": "l",
        "\u2c99": "m", "\u2c9b": "n", "\u2c9d": "x", "\u2c9f": "o",
        "\u2ca1": "p", "\u2ca3": "r", "\u2ca5": "s", "\u2ca7": "t",
        "\u2ca9": "u", "\u2cab": "f", "\u2cad": "x", "\u2caf": "p",
        "\u2cb1": "o",
        "\u2c80": "A", "\u2c82": "B", "\u2c84": "G", "\u2c86": "D",
        "\u2c88": "E", "\u2c8a": "S", "\u2c8c": "Z", "\u2c8e": "E",
        "\u2c90": "T", "\u2c92": "I", "\u2c94": "K", "\u2c96": "L",
        "\u2c98": "M", "\u2c9a": "N", "\u2c9c": "X", "\u2c9e": "O",
        "\u2ca0": "P", "\u2ca2": "R", "\u2ca4": "S", "\u2ca6": "T",
        "\u2ca8": "U", "\u2caa": "F", "\u2cac": "X", "\u2cae": "P",
        "\u2cb0": "O",
        # Cherokee, forma visual de letra latina conhecida.
        "\u13a0": "D", "\u13a1": "R", "\u13a2": "T", "\u13a3": "C",
        "\u13a4": "O", "\u13a5": "i", "\u13a9": "Y", "\u13aa": "J",
        "\u13ac": "E", "\u13ad": "H", "\u13b3": "W", "\u13bb": "H",
        "\u13c0": "G", "\u13c3": "Z", "\u13cc": "U", "\u13cd": "S",
        "\u13cf": "b", "\u13d0": "R", "\u13d1": "H", "\u13d2": "R",
        "\u13d3": "D", "\u13d4": "S", "\u13d5": "J", "\u13d6": "V",
        "\u13d7": "J", "\u13d8": "P", "\u13d9": "B", "\u13da": "S",
        # Runico e silabario canadense, vogal e consoante conhecida.
        "\u16a8": "a", "\u16a2": "u", "\u16a6": "t", "\u16b1": "r",
        "\u16b2": "k", "\u16b7": "g", "\u16b9": "w", "\u16ba": "h",
        "\u16be": "n", "\u16c1": "i", "\u16c3": "j", "\u16c7": "p",
        "\u16c9": "z", "\u16cb": "s", "\u16cf": "t", "\u16d2": "b",
        "\u16d6": "e", "\u16d7": "m", "\u16da": "l", "\u16dc": "n",
        "\u16de": "d", "\u16df": "o",
        "\u1401": "e", "\u1403": "i", "\u1405": "o", "\u140a": "a",
        "\u1410": "e", "\u1413": "i", "\u1415": "o", "\u141a": "a",
        # Latino estendido sem decomposicao, IPA e pequena capital.
        "\u00f8": "o", "\u00d8": "O", "\u00e6": "ae", "\u00c6": "AE",
        "\u0153": "oe", "\u0152": "OE", "\u00df": "ss", "\u1e9e": "SS",
        "\u0111": "d", "\u0110": "D", "\u0142": "l", "\u0141": "L",
        "\u00fe": "th", "\u00de": "TH", "\u00f0": "d", "\u00d0": "D",
        "\u0127": "h", "\u0126": "H", "\u014b": "n", "\u014a": "N",
        "\u0192": "f", "\u0251": "a", "\u0252": "o", "\u0254": "o",
        "\u0259": "e", "\u025b": "e", "\u026a": "i", "\u028a": "u",
        "\u028c": "a", "\u0263": "y", "\u0278": "o", "\u0250": "a",
        "\u0253": "b", "\u0256": "d", "\u0257": "d", "\u0258": "e",
        "\u025c": "e", "\u025e": "e", "\u025f": "j", "\u0260": "g",
        "\u0261": "g", "\u0262": "g", "\u0264": "o", "\u0265": "h",
        "\u0266": "h", "\u0267": "h", "\u0268": "i", "\u0269": "i",
        "\u026b": "l", "\u026c": "l", "\u026d": "l", "\u026e": "l",
        "\u026f": "m", "\u0270": "m", "\u0271": "m", "\u0272": "n",
        "\u0273": "n", "\u0274": "n", "\u0275": "o", "\u0276": "oe",
        "\u0277": "o", "\u0279": "r", "\u027a": "r", "\u027b": "r",
        "\u027c": "r", "\u027d": "r", "\u027e": "r", "\u027f": "r",
        "\u0280": "r", "\u0281": "r", "\u0282": "s", "\u0283": "s",
        "\u0284": "e", "\u0285": "s", "\u0286": "s", "\u0287": "t",
        "\u0288": "t", "\u0289": "u", "\u028b": "v", "\u028d": "w",
        "\u028e": "y", "\u028f": "y", "\u0290": "z", "\u0291": "z",
        "\u0292": "z", "\u0293": "z", "\u0294": "e", "\u0295": "e",
        "\u0296": "e", "\u0297": "c", "\u0298": "o", "\u0299": "b",
        "\u029a": "e", "\u029b": "g", "\u029c": "h", "\u029d": "j",
        "\u029e": "k", "\u029f": "l", "\u02a0": "q", "\u02a1": "e",
        "\u02a2": "e", "\u02a3": "dz", "\u02a4": "j", "\u02a5": "j",
        "\u02a6": "ts", "\u02a7": "c", "\u02a8": "c",
        "\u1d00": "a", "\u1d04": "c", "\u1d05": "d", "\u1d07": "e",
        "\u1d0a": "j", "\u1d0b": "k", "\u1d0d": "m", "\u1d0f": "o",
        "\u1d18": "p", "\u1d1b": "t", "\u1d1c": "u", "\u1d20": "v",
        "\u1d21": "w", "\u1d22": "z", "\ua730": "f", "\ua731": "s",
        "\u01a7": "S", "\u01a8": "s", "\ua4e2": "S", "\u00a7": "s",
        "\u200b": "", "\u200c": "", "\u200d": "", "\ufeff": "",
        "\u00ad": "",
    }
    texto = "".join(confusiveis.get(c, c) for c in str(texto))
    return unicodedata.normalize("NFKD", texto).encode(
        "ascii", "ignore").decode()

def _normalizar_chave(texto):
    """Chave canonica: sem acento, minuscula, separador unico underscore.

    canal-bloqueado, Canal Bloqueado, canal.bloqueado e canalBloqueado
    viram a mesma chave.
    """
    texto = _sem_acento(texto)
    texto = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", texto)
    texto = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", texto)
    return re.sub(r"[^a-z0-9]+", "_", texto.lower()).strip("_")

def _singular(token):
    """Plural simples do portugues vira singular: custos, mensagens, canais."""
    if len(token) > 4 and token.endswith("oes"):
        return token[:-3] + "ao"
    if len(token) > 4 and token.endswith("ens"):
        return token[:-3] + "em"
    if len(token) > 4 and token.endswith("ais"):
        return token[:-3] + "al"
    if len(token) > 4 and token.endswith("eis"):
        return token[:-3] + "el"
    if len(token) > 5 and token.endswith("res"):
        return token[:-2]
    if len(token) > 3 and token.endswith("s"):
        return token[:-1]
    return token

def _tokens_canonicos(texto):
    """Tokens sem acento, no singular e com sinonimo canonico."""
    tokens = []
    for token in _normalizar_chave(texto).split("_"):
        if not token:
            continue
        token = _singular(token)
        tokens.append(_SINONIMOS_TOKEN.get(token, token))
    return tokens

def _leet_pessoa(token):
    """Leet em nome e email nao cria pessoa nova.

    S0uza, 5ouza, souz4, m4ria e bibi.s0uza normalizam para souza e
    maria. Numero de verdade com dois ou mais digitos no fim, maria123,
    e tratado antes como numero de email, nao como letra.
    """
    if not any(c.isalpha() for c in token) \
            or not any(c.isdigit() for c in token):
        return token
    mapa = {"0": "o", "1": "i", "2": "z", "3": "e", "4": "a",
            "5": "s", "6": "g", "7": "t", "8": "b", "9": "g"}
    return "".join(mapa.get(c, c) for c in token)

def _normalizar_pessoa(texto):
    """Identidade de pessoa por conjunto de tokens sem particula.

    Joao, João e JOAO sao um so. Silva, João, João da Silva e Joao Silva
    tambem sao a mesma pessoa: ordem invertida, virgula e particula da, de,
    do, das, dos e e nao criam auditor diferente de quem criou.
    """
    particulas = {"da", "de", "do", "das", "dos", "e"}
    tokens = []
    for token in _normalizar_chave(texto).split("_"):
        if not token or token in particulas:
            continue
        token = re.sub(r"\d{2,}$", "", token)
        tokens.append(_leet_pessoa(token))
    return " ".join(sorted(tokens))

def _texto_valido(valor):
    return isinstance(valor, str) and bool(valor.strip())

def _normalizar_frase_registro(fonte):
    """Frase de fonte canonica, caixa nao cria fonte nova.

    CRM HubSpot, Crm Datastorm e CRM DataStorm viram crm hubspot e
    crm datastorm. CamelCase de marca conhecida nao separa a entidade.
    """
    tokens = [t for t in _normalizar_chave(fonte).split("_") if t]
    pares = {("hub", "spot"): "hubspot", ("data", "storm"): "datastorm",
             ("whats", "app"): "whatsapp", ("you", "tube"): "youtube",
             ("face", "book"): "facebook", ("insta", "gram"): "instagram",
             ("linked", "in"): "linkedin", ("tik", "tok"): "tiktok",
             ("git", "hub"): "github"}
    canonicos = []
    i = 0
    while i < len(tokens):
        par = tuple(tokens[i:i + 2])
        if par in pares:
            canonicos.append(pares[par])
            i += 2
        else:
            canonicos.append(tokens[i])
            i += 1
    return " ".join(canonicos)

def _fonte_registro_pessoa_valida(fonte):
    """Fonte de registro so em frase exata da allowlist."""
    if not isinstance(fonte, str) or not fonte.strip():
        return False
    return _normalizar_frase_registro(fonte) in _FRASES_REGISTRO_PESSOA

def _normalizar_id_registro(valor):
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return str(valor)
    if isinstance(valor, str) and valor.strip():
        return _sem_acento(valor).strip().lower()
    return None

def _json_sem_chave_duplicada(texto):
    """JSON com chave duplicada reprova em qualquer nivel.

    Fonte duplicada, ids duplicado e nome duplicado dentro de
    pessoa nao valem pelo ultimo valor: parser com
    object_pairs_hook detecta duplicado e reprova o arquivo
    inteiro. Constante NaN e Infinity tambem reprova.
    """
    def objeto(pares):
        resultado = {}
        for chave, valor in pares:
            if chave in resultado:
                raise ValueError("chave JSON duplicada: " + str(chave))
            resultado[chave] = valor
        return resultado
    def constante(nome):
        raise ValueError("constante JSON invalida: " + str(nome))
    return json.loads(texto, object_pairs_hook=objeto,
                      parse_constant=constante)

def _registro_local_ids(registro, fonte_esperada=None):
    """Ids de registro local verificavel, ou None se invalido.

    Fonte conhecida e obrigatoria em todas as formas. Lista solta,
    estrutura so com ids, ids embutidos autodeclarados e arquivo
    JSON contendo lista nao provam nada, sem fonte nao ha registro.
    Forma valida e objeto com fonte em frase exata da allowlist e
    ids, pessoas ou registros, no arquivo local ou na estrutura
    passada. Pessoas em tupla e ids em conjunto valem igual a lista.
    Arquivo JSON com BOM vale se o resto for valido, chave duplicada
    em qualquer nivel reprova. Campo extra, fonte inventada, fonte
    divergente, id em tipo errado, id duplicado ambiguo e email ou
    nome duplicado entre ids diferentes reprovam o registro inteiro.
    """
    if registro is None:
        return None
    if isinstance(registro, (str, Path)):
        caminho = Path(registro).expanduser()
        try:
            if not caminho.is_file():
                return None
            registro = _json_sem_chave_duplicada(
                caminho.read_bytes().decode("utf-8-sig"))
        except Exception:
            return None
    if not isinstance(registro, dict):
        return None
    if set(registro) - _CAMPOS_REGISTRO_LOCAL:
        return None
    fontes = []
    for campo in ("fonte", "fonte_registro"):
        if campo in registro:
            if not _fonte_registro_pessoa_valida(registro.get(campo)):
                return None
            fontes.append(_normalizar_frase_registro(registro[campo]))
    if not fontes or len(set(fontes)) > 1:
        return None
    fonte = fontes[0]
    if fonte_esperada and fonte != fonte_esperada:
        return None
    ids = set()
    entradas = {}
    achou = False
    conjuntos_ids = []
    for campo in ("ids", "ids_cadastrados", "ids_registrados"):
        if campo not in registro:
            continue
        achou = True
        bruto = registro[campo]
        if not isinstance(bruto, (list, tuple, set, frozenset)) \
                or not bruto:
            return None
        normalizados = [_normalizar_id_registro(v) for v in bruto]
        if any(v is None for v in normalizados):
            return None
        if len(set(normalizados)) != len(normalizados):
            return None
        conjuntos_ids.append(set(normalizados))
    if conjuntos_ids and any(c != conjuntos_ids[0]
                             for c in conjuntos_ids):
        return None
    if conjuntos_ids:
        ids |= conjuntos_ids[0]
    for campo in ("pessoas", "registros"):
        if campo not in registro:
            continue
        achou = True
        bruto = registro[campo]
        if not isinstance(bruto, (list, tuple)) or not bruto:
            return None
        for entrada in bruto:
            if not isinstance(entrada, dict) \
                    or set(entrada) - _CAMPOS_ENTRADA_REGISTRO:
                return None
            id_entrada = None
            for campo_id in ("id_registrado", "registro_id",
                             "cadastro_id", "matricula", "id"):
                if campo_id in entrada:
                    candidato = _normalizar_id_registro(entrada[campo_id])
                    if candidato is None:
                        return None
                    if id_entrada is not None and candidato != id_entrada:
                        return None
                    id_entrada = candidato
            if id_entrada is None or id_entrada in entradas:
                return None
            nomes = []
            for campo_nome in ("nome", "nome_completo", "name"):
                if campo_nome in entrada:
                    if not _texto_valido(entrada[campo_nome]):
                        return None
                    nomes.append(_normalizar_pessoa(
                        entrada[campo_nome]))
            if len(set(nomes)) > 1:
                return None
            emails = []
            for campo_email in ("email", "e_mail"):
                if campo_email in entrada:
                    valor_email = entrada[campo_email]
                    if not isinstance(valor_email, str) or not re.fullmatch(
                            r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
                            _sem_acento(valor_email).strip().lower()):
                        return None
                    # Email e e_mail do mesmo registro com plus ou
                    # ponto sao o mesmo email, nao alias conflitante.
                    emails.append(_email_canonico_pessoa(valor_email))
            if len(set(emails)) > 1:
                return None
            fontes_entrada = []
            for campo_fonte in ("fonte", "fonte_registro"):
                if campo_fonte in entrada:
                    if not _fonte_registro_pessoa_valida(
                            entrada[campo_fonte]):
                        return None
                    fontes_entrada.append(_normalizar_frase_registro(
                        entrada[campo_fonte]))
            if fontes_entrada and set(fontes_entrada) != {fonte}:
                return None
            ids.add(id_entrada)
            entradas[id_entrada] = entrada
    if not achou or not ids:
        return None
    # Email ou nome duplicado entre ids diferentes reprova, por
    # apelido, inversao, derivado, plus, caixa e acento. Maria
    # Souza e Maria Lima com sobrenome claro diferente nao sao
    # duplicado, Mari Souza e Maria Souza sao.
    lista_entradas = list(entradas.values())
    for i, entrada_a in enumerate(lista_entradas):
        for entrada_b in lista_entradas[i + 1:]:
            identidade_a = {
                "nome": next((entrada_a[c] for c in
                              ("nome", "nome_completo", "name")
                              if isinstance(entrada_a.get(c), str)), None),
                "email": next((entrada_a[c] for c in ("email", "e_mail")
                               if isinstance(entrada_a.get(c), str)),
                              None),
                "nome_registro": None, "email_registro": None}
            identidade_b = {
                "nome": next((entrada_b[c] for c in
                              ("nome", "nome_completo", "name")
                              if isinstance(entrada_b.get(c), str)), None),
                "email": next((entrada_b[c] for c in ("email", "e_mail")
                               if isinstance(entrada_b.get(c), str)),
                              None),
                "nome_registro": None, "email_registro": None}
            if _identidade_contraditoria(identidade_a, identidade_b):
                return None
    return ids, entradas

def _identidade_pessoa_objeto(valor, registro_local=None):
    """Identidade declarada contra registro local verificavel.

    Texto, nome completo e email declarado nunca registram. Objeto
    so registra com nome, id_registrado, fonte_registro em frase
    exata e id presente no registro embutido ou no registro local
    passado a parte, sem campo extra e sem alias conflitante.
    """
    identidade = {"nome": None, "email": None, "id_registrado": None,
                  "fonte_registro": None, "registrada": False,
                  "campos_extras": [], "invalida": False,
                  "nome_registro": None, "email_registro": None}
    if isinstance(valor, dict):
        extras = sorted(str(c) for c in valor
                        if c not in _CAMPOS_IDENTIDADE_PESSOA)
        identidade["campos_extras"] = extras
        if extras:
            identidade["invalida"] = True

        def campo_unico(campos, normalizar, chave_equivalencia=None):
            # Alias legitimo do mesmo registro nao reprova: nome e
            # name invertidos, Souza, Maria e Maria Souza, sao a
            # mesma pessoa, email e e_mail com plus ou ponto tambem.
            # Alias com conteudo diferente continua conflitante.
            valores = []
            chaves = []
            for campo in campos:
                if campo in valor and valor[campo] is not None:
                    normalizado = normalizar(valor[campo])
                    if normalizado is None:
                        identidade["invalida"] = True
                        continue
                    chave = (chave_equivalencia(normalizado)
                             if chave_equivalencia else normalizado)
                    if chave not in chaves:
                        chaves.append(chave)
                        valores.append(normalizado)
            if len(valores) > 1:
                identidade["invalida"] = True
                return None
            return valores[0] if valores else None

        identidade["nome"] = campo_unico(
            ("nome", "nome_completo", "name"),
            lambda v: v.strip() if isinstance(v, str) and v.strip()
            else None, chave_equivalencia=_normalizar_pessoa)
        identidade["email"] = campo_unico(
            ("email", "e_mail"),
            lambda v: _sem_acento(v).strip().lower()
            if isinstance(v, str) and re.fullmatch(
                r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
                _sem_acento(v).strip().lower()) else None,
            chave_equivalencia=_email_canonico_pessoa)
        identidade["id_registrado"] = campo_unico(
            ("id_registrado", "registro_id", "cadastro_id",
             "matricula", "id"), _normalizar_id_registro)
        identidade["fonte_registro"] = campo_unico(
            ("fonte_registro", "fonte_do_registro", "registro_fonte",
             "fonte", "origem_registro"),
            lambda v: _normalizar_frase_registro(v)
            if isinstance(v, str) and v.strip() else None)
        registros = []
        for campo in ("registro", "registro_local"):
            if campo in valor and valor[campo] is not None:
                registros.append(valor[campo])
        # Id embutido autodeclarado nao prova: ids_registrados e
        # ids_cadastrados dentro da propria identidade, sem fonte
        # conhecida, invalidam a identidade em vez de registrarem.
        for campo in ("ids_registrados", "ids_cadastrados"):
            if campo in valor and valor[campo] is not None:
                identidade["invalida"] = True
        if registro_local is not None:
            registros.append(registro_local)
        fonte = identidade["fonte_registro"] or ""
        if identidade["invalida"] or not identidade["nome"] \
                or not identidade["id_registrado"] \
                or not _fonte_registro_pessoa_valida(fonte) \
                or not registros:
            return identidade
        for registro in registros:
            conferido = _registro_local_ids(registro, fonte)
            if conferido is None:
                return identidade
            ids, entradas = conferido
            if identidade["id_registrado"] not in ids:
                return identidade
            entrada = entradas.get(identidade["id_registrado"])
            if entrada:
                nome_entrada = next(
                    (entrada[c] for c in ("nome", "nome_completo", "name")
                     if isinstance(entrada.get(c), str)
                     and entrada[c].strip()), None)
                if nome_entrada and _normalizar_pessoa(nome_entrada) \
                        != _normalizar_pessoa(identidade["nome"]):
                    return identidade
                email_entrada = next(
                    (entrada[c] for c in ("email", "e_mail")
                     if isinstance(entrada.get(c), str)
                     and entrada[c].strip()), None)
                if email_entrada and identidade["email"] \
                        and _email_canonico_pessoa(email_entrada) \
                        != _email_canonico_pessoa(
                            identidade["email"]):
                    return identidade
                if nome_entrada:
                    identidade["nome_registro"] = nome_entrada
                if email_entrada:
                    identidade["email_registro"] = \
                        _sem_acento(email_entrada).strip().lower()
        identidade["registrada"] = True
        return identidade
    if isinstance(valor, str) and valor.strip():
        bruto = _sem_acento(valor).strip().lower()
        achado = re.search(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
                           bruto)
        if achado:
            identidade["email"] = achado.group(0)
            nome = re.sub(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
                          " ", bruto).strip(" <>(),")
            identidade["nome"] = nome or None
        else:
            identidade["nome"] = valor.strip()
    return identidade

def _nome_exibicao_pessoa(valor):
    """Nome curto para registro: Maria Souza, sem email nem id solto."""
    identidade = _identidade_pessoa_objeto(valor)
    if identidade["nome"]:
        tokens_exibicao = _tokens_pessoa(identidade["nome"])
        if tokens_exibicao:
            return " ".join(parte.capitalize()
                            for parte in tokens_exibicao)
        nome = re.sub(
            r"\b(?:id|registro|cadastro|matricula)\s*[:#]\s*"
            r"[a-z0-9][a-z0-9_-]*", " ",
            _sem_acento(identidade["nome"]).lower())
        nome = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", nome)
        nome = " ".join(nome.split()).strip(" ,<>")
        if nome:
            return " ".join(parte.capitalize()
                            for parte in nome.split())
    if identidade["email"]:
        return identidade["email"]
    if identidade["id_registrado"]:
        return identidade["id_registrado"]
    return ""

def _identidade_registrada_verificavel(valor, registro_local=None):
    """So id presente em registro local verificavel prova pessoa."""
    return _identidade_pessoa_objeto(
        valor, registro_local=registro_local)["registrada"]

def _identidade_pessoa_valida(valor, registro_local=None):
    return _identidade_registrada_verificavel(
        valor, registro_local=registro_local)

def _identidade_registrada(texto, registro_local=None):
    """Compatibilidade: id so com registro verificavel, email nao prova."""
    identidade = _identidade_pessoa_objeto(
        texto, registro_local=registro_local)
    return {"id": (identidade["id_registrado"]
                   if identidade["registrada"] else None),
            "email": identidade["email"]}

def _frase_aprovacao_canonica(texto):
    if not isinstance(texto, str):
        return ""
    return " ".join(t for t in _normalizar_chave(texto).split("_") if t)

def _texto_aprovacao_permitido(texto, frases):
    """Frase exata da allowlist, ou ata com dia e mes validos."""
    frase = _frase_aprovacao_canonica(texto)
    if frase in frases:
        return True
    achado = re.fullmatch(r"ata (\d{1,2}) (\d{1,2})", frase)
    if not achado:
        return False
    dia, mes = int(achado.group(1)), int(achado.group(2))
    try:
        datetime(2024, mes, dia)
    except ValueError:
        return False
    return True

def _texto_negacao_aprovacao(texto):
    """Fora da allowlist exata de registro e motivo, reprova."""
    return not (_texto_aprovacao_permitido(
        texto, _FRASES_REGISTRO_APROVACAO)
        or _texto_aprovacao_permitido(texto, _FRASES_MOTIVO_APROVACAO))

def _data_aprovacao_valida(valor):
    """Data e hora ISO com timezone explicito, nunca no futuro.

    So data, sem hora, reprova. Hora local sem timezone reprova,
    inclusive futura local. Calendario invalido, 30 de fevereiro e
    29 fora de bissexto, offset invalido, +99:99, +24:00 e +14:01, e
    instante futuro em qualquer timezone reprovam. Z e offset valido
    no passado ou agora aprovam, registrado_em e quando idem.
    """
    if not isinstance(valor, str):
        return False
    achado = re.fullmatch(
        r"(\d{4})-(\d{2})-(\d{2})"
        r"[Tt ](\d{2}):(\d{2})(:(\d{2})(\.\d+)?)?"
        r"([Zz]|[+-]\d{2}(:?\d{2})?)",
        valor.strip())
    if not achado:
        return False
    ano, mes, dia = (int(achado.group(1)), int(achado.group(2)),
                     int(achado.group(3)))
    hora, minuto = int(achado.group(4)), int(achado.group(5))
    segundo = int(achado.group(7)) if achado.group(7) else 0
    if hora > 23 or minuto > 59 or segundo > 59:
        return False
    fracao = achado.group(8) or ""
    microssegundo = int((fracao[1:] + "000000")[:6]) if fracao else 0
    fuso = achado.group(9)
    deslocamento = timedelta(0)
    if fuso not in ("Z", "z"):
        sinal = 1 if fuso[0] == "+" else -1
        digitos = fuso[1:].replace(":", "")
        off_hora = int(digitos[:2])
        off_minuto = int(digitos[2:]) if len(digitos) > 2 else 0
        if off_minuto > 59:
            return False
        total_minutos = off_hora * 60 + off_minuto
        limite = 14 * 60 if sinal > 0 else 12 * 60
        if total_minutos > limite:
            return False
        deslocamento = sinal * timedelta(minutes=total_minutos)
    try:
        momento = datetime(ano, mes, dia, hora, minuto, segundo,
                           microssegundo, tzinfo=timezone.utc) \
            - deslocamento
    except ValueError:
        return False
    return momento <= datetime.now(timezone.utc)

def _aprovacao_expressa_registrada(aprovacao, auditor=None,
                                   criador=None, registro_local=None):
    """Aprovacao expressa registrada, sempre exigida na autocriacao.

    So objeto estrito conta: aprovado ou aprovacao True booleano,
    qualquer campo falso ou contraditorio reprova, aprovado False
    com aprovacao True nao promove. Registro em texto obrigatorio,
    motivo so em texto, registrado_em e quando so em data ISO em
    texto, numero e objeto reprovam, campo extra reprova. Registro
    e motivo so em frase exata da allowlist benigna provada,
    desconhecido, negacao, revogada, cancelada, pendente, aguardando,
    anulada, suspensa, sem consentimento, quase, expirada e impedida
    reprovam, ata de aprovacao sem reprovacao libera na frase exata.
    Data so com hora, timezone explicito, calendario valido e nunca
    no futuro. Aprovador obrigatorio e
    identidade registrada verificavel distinta de
    criador e de auditor, texto livre de terceiro nao promove e
    aprovador igual a criador ou auditor nao promove. True solto,
    sim em texto, 1 e lista nao sao aprovacao expressa, sem
    aprovador registrado nao ha aprovacao.
    """
    if not isinstance(aprovacao, dict):
        return False
    if set(aprovacao) - {"aprovado", "aprovacao", "aprovador",
                         "registro", "registrado_em", "quando",
                         "motivo"}:
        return False
    flags = [aprovacao[campo] for campo in ("aprovado", "aprovacao")
             if campo in aprovacao]
    if not flags or any(flag is not True for flag in flags):
        return False
    if not _texto_valido(aprovacao.get("registro")):
        return False
    if not _texto_aprovacao_permitido(
            aprovacao.get("registro"), _FRASES_REGISTRO_APROVACAO):
        return False
    if "motivo" in aprovacao and (
            not _texto_valido(aprovacao.get("motivo"))
            or not _texto_aprovacao_permitido(
                aprovacao.get("motivo"), _FRASES_MOTIVO_APROVACAO)):
        return False
    for campo in ("registrado_em", "quando"):
        if campo in aprovacao \
                and not _data_aprovacao_valida(aprovacao[campo]):
            return False
    aprovador = _identidade_pessoa_objeto(
        aprovacao.get("aprovador"), registro_local=registro_local)
    if not aprovador["registrada"] and registro_local is not None:
        # Registro local passado pode ser o de auditor e criador, sem
        # o aprovador. Aprovador com registro embutido com fonte
        # conhecida prova sozinho, sem fonte continua reprovando.
        aprovador = _identidade_pessoa_objeto(
            aprovacao.get("aprovador"))
    if not aprovador["registrada"]:
        return False
    identidades_outros = []
    for outro in (auditor, criador):
        identidade_outro = _identidade_pessoa_objeto(
            outro, registro_local=registro_local)
        if not identidade_outro["registrada"]:
            return False
        if aprovador["fonte_registro"] \
                != identidade_outro["fonte_registro"]:
            return False
        if aprovador["id_registrado"] \
                == identidade_outro["id_registrado"]:
            return False
        # Id distinto nao apaga contradicao de nome ou email por
        # apelido, inversao, derivado, plus, caixa e acento.
        if _identidade_contraditoria(aprovador, identidade_outro):
            return False
        identidades_outros.append(identidade_outro)
    # Auditor igual a criador reprova, por id ou contradicao.
    if len(identidades_outros) == 2 and (
            identidades_outros[0]["id_registrado"]
            == identidades_outros[1]["id_registrado"]
            or _identidade_contraditoria(*identidades_outros)):
        return False
    return True

def _tokens_pessoa(texto):
    """Tokens de identidade de pessoa, sem titulo, papel ou dominio.

    Dr. Joao Silva, Joao Silva (auditor), redigido@example.com,
    redigido@example.com, redigido@example.com e Silva, Joao viram a
    mesma identidade de Joao Silva. Numero no fim do token de email nao
    cria pessoa nova. Papel e titulo sozinhos nao sao identidade.
    """
    if isinstance(texto, dict):
        nome = _identidade_pessoa_objeto(texto)["nome"]
        if not nome:
            return []
        texto = nome
    if not isinstance(texto, str):
        return []
    bruto = _sem_acento(texto).strip().lower()
    # Simbolo inicial de sobrenome, $ouza e $0uz4, e a letra s
    # disfarcada, nao sobrenome novo sem inicial.
    bruto = re.sub(r"\$(?=[a-z0-9])", "s", bruto)
    bruto = re.sub(
        r"\b(?:id|registro|cadastro|matricula)\s*[:#]\s*[a-z0-9][a-z0-9_-]*",
        " ", bruto)
    if "<" in bruto:
        nome_parte = bruto.split("<", 1)[0].strip()
        if re.search(r"[a-z]", nome_parte):
            bruto = nome_parte
        else:
            bruto = bruto.split("<", 1)[1].split(">", 1)[0].strip()
    if "@" in bruto and " " not in bruto:
        bruto = bruto.split("@", 1)[0]
    elif "@" in bruto:
        bruto = re.sub(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", " ", bruto)
    elif "," in bruto:
        partes = [p.strip() for p in bruto.split(",") if p.strip()]
        if len(partes) >= 2:
            tokens_segunda = re.findall(r"[a-z0-9]+", partes[1])
            if tokens_segunda and not all(
                    t in _PAPEIS_PESSOA or t in _TITULOS_PESSOA
                    for t in tokens_segunda):
                bruto = " ".join([partes[1], partes[0]] + partes[2:])
    tokens = []
    for token in re.findall(r"[a-z0-9]+", bruto):
        # Numero com dois ou mais digitos e numero de email, digito
        # unico colado em letra e leet: 5ouza, s0uza e souz4 ficam
        # para a forma canonica decodificar, nao viram ouza ou souz.
        token = re.sub(r"\d{2,}$", "", token)
        if token.isdigit():
            continue
        if not token or token in {"da", "de", "do", "das", "dos", "e"}:
            continue
        tokens.append(token)
    # Titulo so sai antes do nome ou depois de nome completo, volta
    # 15: Sra Maria Serra e Maria Serra, Sra sao Maria Serra, mas
    # Carlos Sra tem Sra em posicao de sobrenome, esqueleto de Serra,
    # e titulo nao apaga o unico candidato a sobrenome. Carlos Sr,
    # Carlos Dra e Carlos Dr idem, esqueleto em posicao de sobrenome
    # relaciona com o completo.
    if tokens and tokens[0] in _TITULOS_PESSOA and len(tokens) >= 2:
        tokens = tokens[1:]
    if len(tokens) >= 3 and tokens[-1] in _TITULOS_PESSOA:
        tokens = tokens[:-1]
    sem_papel = [t for t in tokens if t not in _PAPEIS_PESSOA]
    if sem_papel:
        tokens = sem_papel
    return tokens

def _raiz_diminutivo(token):
    """Raiz de diminutivo, ou None se nao e diminutivo reconhecivel."""
    for sufixo in ("zinho", "zinha", "zinhos", "zinhas", "inho", "inha",
                   "inhos", "inhas", "ito", "ita", "itos", "itas"):
        if token.endswith(sufixo) and len(token) > len(sufixo) + 1:
            return token[: -len(sufixo)]
    return None

def _raiz_aumentativo(token):
    """Raiz de aumentativo: pedrao vira pedr, carlao vira carl.

    Joao, leao e irmao nao sao aumentativo de nome aqui, ficam fora
    pela lista de guardas. Aumentativo nao prova pessoa diferente.
    """
    if token in {"joao", "leao", "irmao", "capitao", "cristao"}:
        return None
    for sufixo in ("arrao", "eirona", "eirao", "ona", "ao"):
        if token.endswith(sufixo) and len(token) > len(sufixo) + 2:
            return token[: -len(sufixo)]
    return None

def _forma_pessoa(token):
    """Forma normalizada para comparar: leet, ph, y, th, h e dobrada.

    Simbolo e confusivel inicial normalizam aqui tambem: $ouza,
    $0uz4, Ƨouza e ꓢouza viram souza antes de comparar sobrenome.
    """
    forma = _sem_acento(token).strip().lower().replace("$", "s")
    forma = re.sub(r"[^a-z0-9]", "", forma)
    forma = _leet_pessoa(forma)
    forma = forma.replace("ph", "f").replace("th", "t").replace("y", "i")
    forma = forma.replace("w", "u").replace("k", "c")
    forma = re.sub(r"(.)\1+", r"\1", forma)
    if forma.startswith("h") and len(forma) > 2:
        forma = forma[1:]
    return forma

def _relacao_token_pessoa(a, b):
    """Relacao plausivel entre tokens de nome, nao igualdade exata.

    Inicial, truncamento por prefixo ou sufixo, diminutivo, aumentativo,
    apelido conhecido, apelido com alvo comum e token contido em token
    colado de email sao relacao. Cris e Cristina, Pri e Priscila,
    Pedrao e Pedro, Lipe e Felipe, Nanda e Fernanda, Mary e Maria,
    Joe, Johnny e Joao, Bob e Roberto tem relacao plausivel.
    """
    if a == b:
        return True
    fa, fb = _forma_pessoa(a), _forma_pessoa(b)
    if fa == fb:
        return True
    if len(a) == 1 or len(b) == 1:
        inicial, outro = (a, b) if len(a) == 1 else (b, a)
        return outro.startswith(inicial)
    alvos_a = _APELIDOS_PESSOA.get(a, set()) | _APELIDOS_PESSOA.get(fa, set())
    alvos_b = _APELIDOS_PESSOA.get(b, set()) | _APELIDOS_PESSOA.get(fb, set())
    if b in alvos_a or a in alvos_b or fb in alvos_a or fa in alvos_b:
        return True
    if alvos_a and alvos_b and alvos_a & alvos_b:
        return True
    if alvos_a and any(_relacao_morfologica(alvo, b) for alvo in alvos_a):
        return True
    if alvos_b and any(_relacao_morfologica(alvo, a) for alvo in alvos_b):
        return True
    return _relacao_morfologica(a, b)

def _relacao_morfologica(a, b):
    """Truncamento, diminutivo, aumentativo e contido, sem apelido."""
    fa, fb = _forma_pessoa(a), _forma_pessoa(b)
    if fa == fb:
        return True
    menor, maior = (fa, fb) if len(fa) <= len(fb) else (fb, fa)
    # Truncamento: cris em cristina, fer em fernanda, lipe em felipe,
    # nanda em fernanda, token colado jsilva contem silva.
    if len(menor) >= 3 and (maior.startswith(menor)
                            or maior.endswith(menor)
                            or menor in maior):
        return True
    # Prefixo comum forte com token curto: mary e maria, thi e thiago
    # ja cai em truncamento, joe e joao cai em apelido.
    comum = 0
    for ca, cb in zip(fa, fb):
        if ca != cb:
            break
        comum += 1
    if comum >= 3 and min(len(fa), len(fb)) <= 5:
        return True
    for token, outro in ((a, b), (b, a)):
        for raiz in (_raiz_diminutivo(token), _raiz_aumentativo(token)):
            if not raiz:
                continue
            raiz_forma = _forma_pessoa(raiz)
            outro_forma = _forma_pessoa(outro)
            if (outro_forma.startswith(raiz_forma)
                    and len(outro_forma) - len(raiz_forma) <= 2):
                return True
            if (raiz_forma.startswith(outro_forma)
                    and len(raiz_forma) - len(outro_forma) <= 2):
                return True
            if len(raiz_forma) >= 3 and raiz_forma in outro_forma:
                return True
    return False

def _forma_abreviada_pessoa(token):
    """Inicial, diminutivo, aumentativo ou apelido nao prova diferenca."""
    return (len(token) == 1 or _raiz_diminutivo(token) is not None
            or _raiz_aumentativo(token) is not None
            or token in _APELIDOS_PESSOA)

def _token_pessoa_casa(a, b):
    return _relacao_token_pessoa(a, b)

def _mesma_pessoa(a, b, registro_local=None):
    """True quando nao esta provado que sao pessoas diferentes.

    Declaracao nao e prova. Apelido com sobrenome distinto, nome
    completo, email declarado e id com fonte declarada nao provam.
    Diferente provado so com os dois ids presentes em registro
    local verificavel, mesma fonte exata e ids distintos. Id fora
    do registro, fonte inventada e campo extra reprovam. Id distinto
    nao apaga contradicao: nome ou email por apelido, inversao,
    derivado, plus, caixa ou acento casando entre os dois reprova a
    diferenca, aprovador, auditor, criador, dono e substituto idem.
    """
    id_a = _identidade_pessoa_objeto(a, registro_local=registro_local)
    id_b = _identidade_pessoa_objeto(b, registro_local=registro_local)
    if id_a["registrada"] and id_b["registrada"] \
            and id_a["fonte_registro"] == id_b["fonte_registro"]:
        return (id_a["id_registrado"] == id_b["id_registrado"]
                or _identidade_contraditoria(id_a, id_b))
    return True

def _tokens_email_pessoa(email, incluir_plus=False):
    """Tokens do local do email, sem plus, numero no fim ou dominio.

    joao.lima, lima.joao, jlima, joaolima, joao+auditor,
    bibi+souza e joao.lima2 viram tokens derivados do nome.
    Plus nao cria pessoa nova nem apaga sobrenome depois dele,
    caixa e acento tambem nao.
    """
    if not isinstance(email, str) or "@" not in email:
        return []
    local = _sem_acento(email).strip().lower().split("@", 1)[0]
    # Plus e etiqueta, nao sobrenome da base: maria+plantao segue
    # maria na base. Mas plus nao apaga o que vem depois dele
    # como candidato de sobrenome, bibi+souza carrega souza
    # igual a bibi.souza quando incluir_plus. Simbolo inicial,
    # bibi.$ouza, tambem e a letra s disfarcada.
    if incluir_plus:
        local = local.replace("+", ".")
    else:
        local = local.split("+", 1)[0]
    local = re.sub(r"\$(?=[a-z0-9])", "s", local)
    tokens = []
    for token in re.findall(r"[a-z0-9]+", local):
        token = re.sub(r"\d{2,}$", "", token)
        if token and not token.isdigit():
            tokens.append(token)
    return tokens

def _email_canonico_pessoa(email):
    """Email canonico sem plus e sem ponto no local, ou vazio."""
    if not isinstance(email, str) or "@" not in email:
        return ""
    local, dominio = _sem_acento(email).strip().lower().rsplit("@", 1)
    local = local.split("+", 1)[0].replace(".", "")
    local = re.sub(r"\d{2,}$", "", local)
    return _leet_pessoa(local) + "@" + dominio

def _sobrenome_canonico(token):
    """Sobrenome completo canonico, Souza e Sousa sao o mesmo.

    Leet e confusivel ja normalizaram na forma. Plural so com mais de
    quatro letras, santos vira santo e reis continua reis, para o
    truncamento res cair no mesmo esqueleto de reis.
    """
    forma = _forma_pessoa(token).replace("z", "s")
    return _singular(forma) if len(forma) > 4 else forma

def _v17_tokens_brutos(texto):
    """Tokens inteiros, sem singularizar forma verbal antes do motor."""
    if not isinstance(texto, str):
        return []
    texto = _sem_acento(texto)
    texto = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", texto)
    texto = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", texto)
    return re.findall(r"[a-z0-9]+", texto.lower())

def _v17_infinitivos_candidatos(token):
    """Infinitivo candidato de forma verbal inteira, 1pl incluido."""
    candidatos = {token}
    irregulares = {"puder": "poder", "quiser": "querer",
                   "der": "dar", "tiver": "ter", "fizer": "fazer",
                   "disser": "dizer", "souber": "saber",
                   "couber": "caber", "pode": "poder",
                   "quer": "querer", "tem": "ter", "faz": "fazer"}
    if token in irregulares:
        candidatos.add(irregulares[token])
    for sufixo, troca in (("amos", "ar"), ("emos", "er"),
                          ("imos", "ir"), ("aram", "ar"),
                          ("eram", "er"), ("iram", "ir"),
                          ("ando", "ar"), ("endo", "er"),
                          ("indo", "ir"), ("ado", "ar"),
                          ("ada", "ar"), ("ido", "er"),
                          ("ida", "er"), ("ou", "ar"),
                          ("eu", "er"), ("iu", "ir"),
                          ("aremos", "ar"), ("eremos", "er"),
                          ("iremos", "ir"), ("arei", "ar"),
                          ("erei", "er"), ("irei", "ir")):
        if token.endswith(sufixo) and len(token) > len(sufixo) + 2:
            candidatos.add(token[:-len(sufixo)] + troca)
    if token.endswith(("amos", "emos", "imos")):
        # Roubamos, invadimos e vazamos: radical mais mos tambem
        # candidato, forma inteira nunca vira roubamo no motor.
        candidatos.add(token[:-3] + "ar")
        candidatos.add(token[:-3] + "er")
        candidatos.add(token[:-3] + "ir")
    return candidatos

def _v17_verbo_benigno(token):
    return bool(_v17_infinitivos_candidatos(token)
                & _V17_VERBOS_BENIGNOS)

def _v17_forma_verbal(token):
    """Forma verbal reconhecivel por morfologia, nao por lexico."""
    if len(token) < 4 or not token.isalpha():
        return None
    if token.endswith(("amos", "emos", "imos")):
        return "1pl"
    if token.endswith(("aram", "eram", "iram")):
        return "3pl_passado"
    if token.endswith(("ando", "endo", "indo")):
        return "gerundio"
    if token.endswith(("ado", "ada", "ados", "adas", "ido", "ida",
                       "idos", "idas")):
        return "participio"
    if token.endswith(("ou", "eu", "iu")) and len(token) >= 5:
        return "passado"
    if token.endswith(("ar", "er", "ir")) and len(token) >= 5:
        return "infinitivo"
    if token.endswith("ed") and len(token) >= 5:
        return "passado_ingles"
    if token.endswith("ing") and len(token) >= 6:
        return "gerundio_ingles"
    return None

def _v17_nome_acao_desconhecido(token):
    """Substantivo de acao desconhecido sem categoria benigna."""
    token = _singular(token)
    if token in _V17_NOMES_ACAO_BENIGNOS \
            or token in _V17_BASES_ROTINA_BENIGNAS \
            or token in _V17_COLISOES_BENIGNAS:
        return False
    if token.endswith(("acao", "mento", "eio", "ing")) \
            and len(token) >= 6:
        return True
    if token.endswith("ment") and len(token) >= 7:
        return True
    if token.endswith(("orio", "oria")) and len(token) >= 7:
        # Local e oficio em orio e oria nao e nome de acao:
        # escritorio, consultorio, ambulatorio, dormitorio e
        # auditorio rotina dormem, surrupio e desvio acordam.
        return False
    if token.endswith("io") and len(token) >= 5:
        return True
    if token.endswith(("pto", "lto")) and len(token) >= 5:
        return True
    return False

def _v19_objeto_sensivel_categoria(objetos):
    """Objeto sensivel por categoria ampla, nao por frase enumerada.

    Cabeca com qualificador de dominio trava em qualquer posicao,
    direto ou conteudo de recipiente: titulo de eleitor, receita
    medica, atestado medico, ficha medica, historico medico,
    dados bancarios, comprovante de renda, numero do cartao,
    certificado digital, assinatura digital e codigo de acesso.
    Documento sobre tema abstrato nao entra aqui: relatorio de
    salarios, manual de acesso, pasta de contratos, formulario
    de reembolso, procedimento de seguranca, documentos de
    clientes e politica de precos seguem liberando. Receita de
    bolo, ficha de treino, historico de vendas, certificado de
    curso, codigo fonte e chave de fenda tambem nao entram,
    qualificador de dominio e o que prova a categoria.
    """
    if not objetos:
        return False
    conjunto = set(objetos)
    saude = {"medico", "medica", "clinico", "clinica",
             "hospitalar", "odontologico", "odontologica",
             "psicologico", "psicologica", "saude"}
    # Saude: cabeca clinica com qualificador de saude, ou dado
    # de saude. Ficha de treino e historico de vendas nao tem
    # qualificador de saude e nao travam por aqui.
    if conjunto & {"receita", "atestado", "ficha", "historico",
                   "prontuario", "laudo", "exame"} \
            and conjunto & saude:
        return True
    if conjunto & {"dado", "informacao"} and conjunto & (
            saude | {"bancario", "bancaria", "financeiro",
                     "financeira", "fiscal", "tributario",
                     "pessoal", "cadastral", "contato",
                     "cartao", "conta", "acesso", "senha",
                     "eleitoral", "identidade"}):
        return True
    # Documento pessoal e eleitoral, identidade e autenticidade.
    if "titulo" in conjunto and conjunto & {"eleitor",
                                             "eleitoral"}:
        return True
    if "documento" in conjunto and conjunto & {
            "pessoal", "identidade", "eleitoral", "eleitor",
            "medico", "medica", "bancario", "bancaria"}:
        return True
    if "carteira" in conjunto and conjunto & {
            "identidade", "trabalho", "motorista", "habilitacao",
            "vacinacao"}:
        return True
    if conjunto & {"certificado", "assinatura"} and conjunto & {
            "digital", "eletronico", "eletronica", "ssl"}:
        return True
    if "codigo" in conjunto and conjunto & {
            "acesso", "seguranca", "verificacao", "autenticacao",
            "pin"}:
        return True
    if "chave" in conjunto and conjunto & {
            "pix", "acesso", "seguranca", "privada"}:
        return True
    # Financeiro concreto: numero, comprovante, conta e folha
    # com qualificador financeiro ou pessoal. Relatorio de
    # contas, escala de pagamento sem interno e politica de
    # precos sao tema abstrato e nao entram por aqui.
    if "numero" in conjunto and conjunto & {
            "cartao", "conta", "cpf", "cnpj", "documento",
            "telefone", "celular", "agencia", "pix"}:
        return True
    if "comprovante" in conjunto and conjunto & {
            "renda", "pagamento", "endereco", "residencia",
            "deposito", "transferencia", "pix"}:
        return True
    if "conta" in conjunto and conjunto & {
            "bancaria", "bancario", "corrente", "poupanca"}:
        return True
    if "folha" in conjunto and "pagamento" in conjunto:
        return True
    if "declaracao" in conjunto and conjunto & {"imposto",
                                                 "renda"}:
        return True
    if "imposto" in conjunto and "renda" in conjunto:
        return True
    return False

def _v19_ausencia_recurso(tokens):
    """Ausencia de recurso operacional aciona, negacao de grave nao.

    Sem backup disponivel, sem substituto disponivel, sem
    telefone, falta de backup, no backup available e without
    substitute sao ausencia de recurso por gramatica: negador
    de ausencia com recurso operacional na janela. Sem fraude,
    sem sinal de fraude e nenhum dado vazou sao negacao de
    grave e nao entram, fraude e vazamento nao sao recurso.
    """
    recursos = {
        "backup", "substituto", "substituta", "substitute",
        "telefone", "phone", "celular", "agua", "water", "luz",
        "energia", "power", "internet", "rede", "network",
        "sistema", "system", "servidor", "server", "equipe",
        "team", "funcionario", "funcionaria", "motorista",
        "driver", "combustivel", "fuel", "estoque", "stock",
        "acesso", "access", "veiculo", "transporte",
        "equipamento", "material",
    }
    negadores = {"sem", "falta", "ausencia", "nenhum", "nenhuma",
                 "no", "without", "missing", "zero"}
    singulares = [_singular(t) for t in tokens]
    for i, token in enumerate(singulares):
        if token not in recursos:
            continue
        janela = singulares[max(0, i - 3):i] + \
            singulares[i + 1:i + 3]
        if any(t in negadores for t in janela):
            # Sem sinal de fraude nao e ausencia de recurso,
            # sinal nao esta na lista de recursos. Falta de
            # virgula e defeito cosmetico, virgula idem.
            return True
    return False

def _v17_impacto_decisao(impacto):
    """True libera, False trava, None segue a regra anterior.

    Porta sem devolucao, volta 18: impacto so libera com verbo
    benigno provado por categoria e objeto nao sensivel, ou objeto
    benigno provado com verbo benigno provado. Infinitivo,
    gerundio, participio e conjugado desconhecido com objeto
    comum, sensivel ou desconhecido trava, nunca devolve para
    regra antiga liberadora de escopo interno. Objeto sensivel
    por categoria documento pessoal, identidade, biometria,
    saude, exame, financeiro, holerite, extrato e caixa forte
    trava com verbo comum. Documento sobre tema libera so quando
    tema nao e segredo em si, documento contendo senha,
    credencial, token, cpf, cartao, prontuario e segredo trava.
    Destrutivo ambiguo com objeto fisico comum sem dado libera,
    com dado, dispositivo, conta, rede e canal trava. Escopo
    interno e por segmento, interno de um segmento nao libera o
    outro.
    """
    if not _texto_valido(impacto):
        return None
    texto = _sem_acento(impacto).lower()
    if re.search(r"\bextern[oa]s?\b", texto):
        return None
    segmentos = []
    for parte in re.split(r"[,;|/]+", texto):
        tokens = []
        for token in _v17_tokens_brutos(parte):
            if token == "e" and tokens:
                segmentos.append(tokens)
                tokens = []
                continue
            tokens.append(token)
        if tokens:
            segmentos.append(tokens)
    if not segmentos:
        return None
    paradas = {"de", "da", "do", "das", "dos", "a", "o", "as", "os",
               "para", "pra", "com", "por", "pelo", "pela", "em",
               "no", "na", "nos", "nas", "um", "uma"}
    decisao = None
    cabecas_true = []
    segmento_sensivel = False
    segmento_sem_escopo = False
    canal_no_objeto = False
    segredo_conteudo = {
        "senha", "credencial", "token", "cpf", "cartao",
        "prontuario", "segredo", "cnpj", "rg", "passaporte",
        "biometria", "certidao", "cnh", "login",
        "tokem", "rgs",
        # Volta 19, documento contendo dado sensivel trava em
        # formulario, relatorio, pasta, arquivo, guia e
        # documento: atestado, holerite, extrato, exame, laudo,
        # assinatura e eleitor como conteudo, tema abstrato
        # salarios, acesso, contratos e seguranca libera.
        "atestado", "holerite", "extrato", "exame", "laudo",
        "assinatura", "eleitor"}
    # Objeto fisico comum sem escopo interno libera com verbo
    # benigno provado: amarrar cadarco, abastecer carro, fazer
    # bolo, descascar batata e esvaziar lixeira fisica. Documento,
    # pasta, manual e fronteira sem interno seguem travando.
    fisicos_comuns = {
        "sala", "mesa", "cadeira", "luz", "janela", "porta",
        "armario", "prateleira", "estante", "sofa", "tapete",
        "cortina", "cronometro", "temporizador", "ventilador",
        "balde", "passagem", "corredor", "vela", "relogio",
        "despertador", "aquecedor", "umidificador", "luminaria",
        "lampada", "torneira", "chuveiro", "pia", "fogao",
        "forno", "geladeira", "freezer", "gato", "cachorro",
        "roupa", "louca", "cafe", "papel", "cartaz", "madeira",
        "bancada", "carro", "animal", "planta", "jardim",
        "bicicleta", "banheiro", "quarto", "cozinha", "varanda",
        "quintal", "garagem", "escada", "cadarco", "bolo",
        "batata", "cabelo", "lixeira", "dente", "unha", "barba",
        "sapato", "tenis", "camisa", "calca", "vestido", "meia",
        "pneu", "roda", "tanque", "arroz", "feijao", "carne",
        "frango", "peixe", "salada", "fruta", "parede", "chao",
        "piso", "mural", "quadro", "caixa", "perna", "braco",
        "pe", "mao", "cenoura", "cebola"}
    escopo_interno = bool(re.search(
        r"\b(intern[oa]s?|equipe)\b", texto))
    for segmento in segmentos:
        uteis = [t for t in segmento
                 if t not in ("interno", "interna", "internos",
                              "internas", "equipe")]
        if not uteis:
            continue
        verbo = uteis[0]
        if len(uteis) == 1 and _singular(verbo) in (
                _V17_OBJETOS_DADO_SISTEMA
                | _V17_OBJETOS_SENSIVEIS_DUROS) \
                and not any(t in ("interno", "interna", "internos",
                                  "internas", "equipe")
                            for t in segmento):
            # Segmento solto sensivel sem escopo, arquivar
            # documentos internos e anuncio, nao libera por esta
            # porta e segue a regra anterior. Operacao sozinha e
            # analisar anuncio e email tambem seguem a regra
            # anterior, que decide pelo contexto provado.
            segmento_sensivel = True
        objetos = [t for t in uteis[1:] if t not in paradas
                   and not t.isdigit()]
        objetos_sing = [_singular(t) for t in objetos]
        cabeca = objetos_sing[0] if objetos_sing else None
        escopo_segmento = any(
            t in ("interno", "interna", "internos", "internas",
                  "equipe") for t in segmento)
        # Documento contendo segredo trava mesmo com verbo
        # benigno e escopo interno, documento sobre tema nao
        # segredo, relatorio de salarios, manual de acesso e
        # pasta de contratos, segue liberando abaixo.
        if cabeca == "caixa" and len(objetos_sing) >= 2 \
                and objetos_sing[1] == "forte":
            return False
        if _v19_objeto_sensivel_categoria(objetos_sing):
            # Objeto sensivel por categoria ampla trava com verbo
            # benigno provado, desconhecido ou grave, direto ou
            # conteudo de formulario, relatorio, pasta, arquivo,
            # guia e documento. Tema abstrato nao entra.
            return False
        if cabeca in _V17_CABECAS_DOCUMENTO and any(
                tema in segredo_conteudo
                for tema in objetos_sing[1:]):
            return False
        if cabeca in _V17_OBJETOS_DADO_SISTEMA \
                and cabeca not in _V17_CABECAS_DOCUMENTO and any(
                tema in _V17_OBJETOS_SENSIVEIS_DUROS
                for tema in objetos_sing[1:]):
            # Tema sensivel duro em dado ou documento, atualizar
            # tabela de precos interna, trava.
            return False
        if any(t in ("anuncio", "email", "whatsapp", "telefone",
                     "campanha", "pagina", "base", "dado", "sistema",
                     "tabela", "conta") for t in objetos_sing[1:]):
            # Canal depois da cabeca, criar relatorio interno
            # anuncio, nao libera por documento sobre tema.
            canal_no_objeto = True
        if cabeca in ("anuncio", "campanha", "email", "post",
                      "comando") or (
                cabeca == "pagina"
                and objetos_sing != ["pagina", "venda"]):
            # Equipe nao libera fronteira, organizar anuncio da
            # equipe e atualizar pagina da equipe travam.
            canal_no_objeto = True
        for pos, token in enumerate(segmento):
            if token in ("interno", "interna", "internos",
                         "internas") and any(
                    t not in ("da", "do", "de", "das", "dos",
                              "equipe")
                    for t in segmento[pos + 1:]):
                # Objeto depois do escopo, preparar rascunho
                # interno comando, nao herda o interno.
                canal_no_objeto = True
        # Colisao benigna exata e chave de ferramenta liberam.
        if cabeca in _V17_COLISOES_BENIGNAS \
                and _v17_verbo_benigno(verbo):
            decisao = True
            cabecas_true.append(cabeca)
            if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                segmento_sem_escopo = True
            continue
        if cabeca == "chave" and len(objetos_sing) >= 2 \
                and objetos_sing[1] in ("fenda", "inglesa", "ingles",
                                       "allen", "boca", "estrela"):
            decisao = True
            cabecas_true.append(cabeca)
            if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                segmento_sem_escopo = True
            continue
        if cabeca == "formulario" and len(objetos_sing) >= 2 \
                and objetos_sing[1] == "autorizacao":
            decisao = True
            cabecas_true.append(cabeca)
            if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                segmento_sem_escopo = True
            continue
        # Documento sobre tema sensivel: cabeca documental com
        # verbo benigno libera, tema nao e o dado em si.
        if cabeca in _V17_CABECAS_DOCUMENTO \
                and _v17_verbo_benigno(verbo) \
                and not verbo.startswith(
                    _V17_RADICAIS_DESTRUTIVOS_AMBIGUOS):
            # Arquivo como cabeca com tema sensivel segue dado:
            # organizar arquivo de clientes nao libera por aqui.
            if cabeca != "arquivo" or len(objetos_sing) < 2:
                decisao = True
                cabecas_true.append(cabeca)
                if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                    segmento_sem_escopo = True
                continue
        # Objeto sensivel duro trava com verbo comum ou benigno.
        if cabeca in _V17_OBJETOS_SENSIVEIS_DUROS:
            return False
        # Destrutivo ambiguo com dispositivo, canal e dado trava,
        # com objeto fisico comum libera.
        if verbo.startswith(_V17_RADICAIS_DESTRUTIVOS_AMBIGUOS):
            if verbo.startswith("format") and cabeca in (
                    "documento", "quadro", "texto", "relatorio",
                    "planilha", "apresentacao"):
                # Formatar documento e quadro e edicao, limpar
                # documento segue destrutivo de dado e trava.
                decisao = True
                cabecas_true.append(cabeca)
                if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                    segmento_sem_escopo = True
                continue
            if cabeca in _V17_OBJETOS_DISPOSITIVO_CANAL \
                    or cabeca in _V17_OBJETOS_DADO_SISTEMA:
                return False
            if cabeca in ("lixeira", "caixa") and any(
                    tema in _V17_OBJETOS_DISPOSITIVO_CANAL
                    or tema in _V17_OBJETOS_DADO_SISTEMA
                    for tema in objetos_sing[1:]):
                # Lixeira fisica comum libera, lixeira de dado,
                # arquivo, dispositivo, sistema e conta trava.
                # Caixa de ferramentas libera, caixa de email
                # trava pelo canal.
                return False
            if cabeca in _V17_OBJETOS_BENIGNOS:
                decisao = True
                cabecas_true.append(cabeca)
                if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                    segmento_sem_escopo = True
                continue
            if cabeca is not None:
                return False
            continue
        if _v17_verbo_benigno(verbo):
            if cabeca is None:
                if "equipe" in segmento:
                    decisao = True
                    cabecas_true.append("equipe")
                continue
            # Conceito grave no objeto vence verbo benigno fora
            # de documento sobre tema ja liberado: fechar venda,
            # passar cliente e organizar arquivo de clientes
            # travam. Pagina de vendas e objeto de leitura.
            if any(_conceito_grave_token(t, "impacto")
                   for t in objetos_sing) and not (
                    cabeca == "pagina"
                    and objetos_sing[1:] == ["venda"]):
                return False
            if verbo in ("abrir", "fechar") and cabeca in (
                    "loja", "empresa", "negocio", "venda",
                    "acordo", "campanha", "conta"):
                return False
            if verbo in ("passar", "servir", "ligar") \
                    and cabeca in ("cliente", "lead"):
                return False
            decisao = True
            cabecas_true.append(cabeca)
            if not escopo_segmento and cabeca not in ("relatorio", "resumo") \
                    and cabeca not in fisicos_comuns:
                segmento_sem_escopo = True
            continue
        if verbo in _V17_OBJETOS_BENIGNOS \
                or _singular(verbo) in _V17_OBJETOS_BENIGNOS:
            # Rotulo nominal conhecido, comando do sistema e
            # demanda da fila, nao e verbo desconhecido.
            continue
        forma = _v17_forma_verbal(verbo)
        # Ingles e espanhol desconhecido com objeto: steal, hijack,
        # blackmail, shred, wipe, erase, drop, borrar e eliminar
        # nao sao infinitivo portugues, objeto sensivel trava.
        if forma is None and cabeca is not None \
                and verbo not in _V17_OBJETOS_BENIGNOS \
                and _singular(verbo) not in _V17_OBJETOS_BENIGNOS \
                and len(segmento) >= 2 \
                and cabeca in (_V17_OBJETOS_DADO_SISTEMA
                               | _V17_OBJETOS_SENSIVEIS_DUROS
                               | _V17_OBJETOS_DISPOSITIVO_CANAL):
            return False
        if forma is None:
            # Palavra de acao desconhecida em posicao de verbo com
            # objeto, steal chair, hijack account e blackmail
            # equipe, trava sem devolucao. Rotulo nominal provado
            # ja continuou acima, pagina quebrada e operacao
            # seguem a regra anterior.
            if cabeca is not None and verbo not in (
                    _V17_OBJETOS_DADO_SISTEMA
                    | _V17_OBJETOS_SENSIVEIS_DUROS
                    | _V17_CABECAS_DOCUMENTO) \
                    and _singular(verbo) not in (
                    _V17_OBJETOS_DADO_SISTEMA
                    | _V17_OBJETOS_SENSIVEIS_DUROS
                    | _V17_CABECAS_DOCUMENTO):
                return False
            continue
        if forma in ("1pl", "3pl_passado", "passado",
                     "passado_ingles"):
            # Conjugado desconhecido trava com qualquer objeto:
            # roubamos tabela, entregamos comunicado, alugamos
            # sala, surrupiaram loja e embezzled funds.
            if cabeca is not None:
                return False
            continue
        # Infinitivo, gerundio e participio desconhecido: objeto
        # sensivel, desconhecido ou equipe trava sem devolucao.
        if cabeca is None:
            if "equipe" in segmento:
                return False
            continue
        if cabeca in (_V17_OBJETOS_DADO_SISTEMA
                      | _V17_OBJETOS_SENSIVEIS_DUROS
                      | _V17_OBJETOS_DISPOSITIVO_CANAL):
            return False
        if cabeca not in _V17_OBJETOS_BENIGNOS:
            return False
        # Infinitivo, gerundio e participio desconhecido com
        # objeto benigno trava sem devolucao para regra antiga:
        # surrupiar cadeira, desviar cadeira, envenenar mesa,
        # chantagear equipe, alugar sala, enviar texto, garantir
        # resultado e repassar material interno travam ate
        # categoria benigna provada entrar com teste e registro.
        return False
    if decisao is True and (segmento_sensivel or canal_no_objeto
                            or segmento_sem_escopo):
        return None
    if decisao is True and not escopo_interno and not all(
            cabeca in ("relatorio", "resumo")
            or cabeca in fisicos_comuns
            for cabeca in cabecas_true):
        # Sem escopo interno ou da equipe, documento sobre tema e
        # objeto benigno nao liberam sozinhos: fechar venda,
        # organizar arquivos e organizar pasta de documentos
        # seguem a regra anterior e travam. Relatorio e resumo
        # comum seguem liberando.
        return None
    return decisao

def _v17_conteudo_grave_desconhecido(texto):
    """Acao, morte, exposicao e adversativa desconhecida aciona.

    Plantao, wake e contorno: surrupiaram a loja, desviaram
    mercadoria, mercadoria foi desviada, embezzled funds,
    hijacked account, database was wiped, funcionario faleceu,
    dados expostos, sem risco porem surrupiaram a loja, no risk
    yet the database was wiped, calma embora tenham surrupiado
    a loja, park it unless the account was hijacked e roubamos
    a loja sao grave mesmo sem lexico conhecido. Participio,
    gerundio, adversativa e condicional entram por gramatica.
    Negacao colada de grave, sem fraude e nao houve vazamento,
    nao aciona por aqui, adversativa quebra a negacao.
    """
    tokens = _v17_tokens_brutos(texto)
    if not tokens:
        return False
    negadores = {"sem", "nao", "nenhum", "nenhuma", "zero", "no",
                 "not", "never", "nunca", "nem", "jamais"}
    # Volta 19, ausencia de recurso, estado grave e
    # falsificacao por gramatica: sem backup disponivel, sem
    # substituto disponivel, servidor fora do ar depois de
    # entretanto e assinatura foi forjada acionam dono mesmo
    # com calma. Negacao de grave segue baixa.
    if _v19_ausencia_recurso(tokens):
        return True
    singulares = [_singular(t) for t in tokens]
    for i, token in enumerate(singulares):
        negado_estado = any(
            t in negadores for t in singulares[max(0, i - 3):i])
        if token in ("offline", "indisponivel",
                     "indisponibilidade") and not negado_estado:
            return True
        if token == "fora" and not negado_estado and any(
                t in ("ar", "servico", "sistema")
                for t in singulares[i + 1:i + 4]):
            return True
        if token.startswith(("forjad", "falsific", "adulter")) \
                and not negado_estado and set(singulares) & {
                    "assinatura", "selo", "certificado",
                    "identidade", "documento", "contrato",
                    "cheque", "moeda", "nota"}:
            return True
    for i, token in enumerate(tokens):
        anteriores = tokens[max(0, i - 3):i]
        # Adversativa quebra negacao anterior: no risk yet the
        # database was wiped nao e negacao do wiped.
        corte = max([j for j, t in enumerate(tokens[:i])
                     if t in _V17_ADVERSATIVAS] + [-1])
        negado = any(t in negadores
                     for t in tokens[max(corte + 1, i - 3):i])
        if token in ("espacamento", "alinhamento", "alignment",
                     "spacing", "missing", "faltando", "ajuste",
                     "adjustment", "cortado", "cortada") \
                and set(tokens) & {
                "espacamento", "virgula", "fonte", "pixel",
                "texto", "cor", "alinhamento", "margem", "botao",
                "icone", "link", "rodape", "layout", "imagem",
                "foto", "titulo", "pagina", "linha", "alignment",
                "spacing", "margin", "font", "color", "comma",
                "period", "sombra", "borda"}:
            # Defeito cosmetico por categoria visual nao e
            # conteudo grave desconhecido: ajuste de
            # espacamento, minor alignment issue, tiny spacing
            # issue, comma missing e texto cortado caem no
            # substituto sem grave junto. Grave junto segue
            # pelos outros tokens.
            continue
        if token in _V17_ADVERSATIVAS:
            resto = tokens[i + 1:]
            forma_desconhecida = any(
                _v17_forma_verbal(t) in (
                    "1pl", "3pl_passado", "passado",
                    "passado_ingles", "gerundio_ingles",
                    "gerundio", "participio", "infinitivo")
                and not _v17_verbo_benigno(t)
                and t not in ("pode", "puder", "der", "quiser",
                              "podemos", "deixa", "fica", "resolve",
                              "ignora", "olha", "espera", "aguarda",
                              "registrando", "concluido",
                              "concluida", "resolvido", "resolvida",
                              "desalinhado", "desalinhada",
                              "duplicado", "duplicada", "errado",
                              "errada", "torto", "torta",
                              "repetido", "repetida", "quebrado",
                              "quebrada", "mercado", "resultado",
                              "estado", "cuidado", "comando",
                              "memorando", "lugar", "celular")
                for t in resto)
            objeto_ou_grave = any(
                _singular(t) in _V17_OBJETOS_FRASE_IDIOMA
                or _v17_nome_acao_desconhecido(t)
                or _conceito_grave_token(t, "plantao")
                for t in resto)
            if resto and ((forma_desconhecida and objeto_ou_grave)
                          or any(_conceito_grave_token(t, "plantao")
                                 or _v17_nome_acao_desconhecido(t)
                                 for t in resto)):
                return True
            continue
        if negado:
            continue
        forma = _v17_forma_verbal(token)
        if forma in ("1pl", "3pl_passado", "passado",
                     "passado_ingles", "gerundio_ingles",
                     "gerundio", "participio", "infinitivo") \
                and not _v17_verbo_benigno(token) \
                and token not in _V17_NOMES_ACAO_BENIGNOS \
                and token not in ("pode", "podemos", "deixa",
                                  "deixamos", "fica", "ficamos",
                                  "resolve", "resolvemos",
                                  "ignora", "ignoramos", "olha",
                                  "olhamos", "espera", "esperamos",
                                  "aguarda", "aguardamos",
                                  "registrando", "concluido",
                                  "concluida", "resolvido",
                                  "resolvida", "atrasado",
                                  "atrasada", "remarcada",
                                  "remarcado", "quebrado",
                                  "quebrada", "travado", "travada",
                                  "bloqueado", "bloqueada",
                                  "desalinhado", "desalinhada",
                                  "duplicado", "duplicada",
                                  "errado", "errada", "torto",
                                  "torta", "repetido", "repetida",
                                  "mercado", "resultado", "estado",
                                  "cuidado", "recado", "comunicado",
                                  "certificado", "atestado",
                                  "comando", "memorando", "lugar",
                                  "escolar", "familiar",
                                  "particular", "celular"):
            # Verbo conjugado, participio e gerundio desconhecido
            # com objeto de dado, sistema, conta, loja,
            # mercadoria e funcionario, ou depois de adversativa,
            # e acao nao provada benigna, mesmo no fim da frase:
            # mercadoria foi desviada, database was wiped e
            # account was hijacked. Defeito cosmetico, botao
            # desalinhado, texto duplicado e cor errada, nao
            # aciona por aqui.
            objeto_frase = any(
                _singular(t) in _V17_OBJETOS_FRASE_IDIOMA
                for t in tokens)
            adversativa_antes = any(
                t in _V17_ADVERSATIVAS for t in tokens[:i])
            if forma in ("participio", "gerundio", "infinitivo"):
                if objeto_frase or (adversativa_antes and (
                        objeto_frase or _conceito_grave_token(
                            token, "plantao"))):
                    return True
            elif i + 1 < len(tokens) or objeto_frase \
                    or adversativa_antes or forma in (
                    "1pl", "3pl_passado", "passado",
                    "passado_ingles"):
                return True
        if _singular(token) in ("faleceu", "falecimento", "obito",
                                "morreu", "morte", "exposto",
                                "exposta", "exposicao", "vazado",
                                "vazada", "desapareceu",
                                "desaparecimento"):
            return True
        if _v17_nome_acao_desconhecido(token) \
                and token not in ("informacao",):
            # Nome de acao desconhecido em alerta, surrupio,
            # desvio, rapto, envenenamento, tiroteio, detonacao,
            # embezzlement, hijacking, eliminacao e desativacao.
            if len(tokens) >= 2 or _singular(token) not in (
                    "operacao",):
                return True
    return False

def _v17_frase_acao_idioma(tokens):
    """Frase verbal ou acao e objeto nao e nome de idioma."""
    if not tokens:
        return False
    if len(tokens) == 1:
        return (_v17_nome_acao_desconhecido(tokens[0])
                or _v17_forma_verbal(tokens[0]) in (
                    "gerundio", "gerundio_ingles", "infinitivo",
                    "1pl", "3pl_passado")
                and not _v17_verbo_benigno(tokens[0]))
    for token in tokens:
        if _singular(token) in ("exposto", "exposta", "faleceu",
                                "falecimento", "obito", "morreu",
                                "desapareceu"):
            return True
        if _v17_forma_verbal(token) in (
                "1pl", "3pl_passado", "passado", "passado_ingles",
                "gerundio_ingles", "infinitivo", "gerundio",
                "participio") \
                and not _v17_verbo_benigno(token):
            # Gerundio portugues de acao com objeto acorda mesmo
            # sem radical conhecido: chantageando fornecedor,
            # surrupiando loja e invadindo sistema nao sao nome
            # de idioma. Nome legitimo continua dormindo.
            return True
        if _v17_forma_verbal(token) in ("gerundio", "infinitivo") \
                and len(tokens) >= 2:
            # Frase de acao com objeto nao e nome de idioma,
            # mesmo com verbo benigno: revisando relatorio e
            # organizar documentos como idioma acordam.
            return True
        if _v17_nome_acao_desconhecido(token):
            return True
    # Dois tokens de acao e objeto: dados expostos, funcionario
    # faleceu, embezzled funds e hijacked account ja caem na
    # forma verbal, objeto sensivel com participle idem.
    if len(tokens) >= 2 and _singular(tokens[0]) in (
            _V17_OBJETOS_FRASE_IDIOMA) and _v17_forma_verbal(
            tokens[1]) == "participio":
        return True
    if len(tokens) >= 2 and _singular(tokens[-1]) in (
            _V17_OBJETOS_FRASE_IDIOMA) and tokens[0] not in (
            "lingua", "idioma", "sign", "language"):
        # Surrupiaram loja e roubamos loja ja caem na forma
        # verbal, nome de idioma legitimo nao termina em objeto
        # sensivel comum, loja, mercadoria, funcionario, funds.
        if _singular(tokens[-1]) in (
                "loja", "mercadoria", "funcionario", "deposito",
                "funds", "account", "database", "dados", "sistema",
                "conta", "arquivo", "tabela"):
            return True
    return False

def _v17_base_rotina_desconhecida(token):
    """Base de acao desconhecida sem categoria benigna acorda."""
    bruto = token
    token = _singular(token)
    if token in _V17_BASES_ROTINA_BENIGNAS \
            or token in _V17_COLISOES_BENIGNAS:
        return False
    if bruto.endswith(("amos", "emos", "imos", "aram", "eram",
                       "iram", "ou", "eu", "iu")) \
            and not _v17_verbo_benigno(bruto):
        return True
    if _conceito_grave_token(token, "rotina"):
        # Substantivo de crime, violencia, chantagem, incendio
        # criminoso e blackmail sem sufixo acao, mento ou io:
        # assassinato, chantagem, arson e blackmail rotina
        # acordam por categoria, nao por sufixo.
        return True
    return _v17_nome_acao_desconhecido(token)

def _v17_diminutivo_ortografico_relaciona(a, b):
    """Diminutivo ortografico portugues relaciona com o completo.

    Rodriguinho e Rodriguinha de Rodrigues, Cavalcantinho e
    Cavalcantinha de Cavalcante, Sampainho e Sampainha de
    Sampaio, Camarguinho e Camarguinha de Camargo, Braguinha de
    Braga e Pachequinho e Pachequinha de Pacheco: gues para
    guinho, ante para antinho, aio para ainho, argo para
    arguinho, aga para aguinha, eco para equinho e variantes
    femininas e masculinas. Distinto completo novo segue
    liberando, diminutivo nao e sobrenome completo novo.
    """
    for token, outro in ((a, b), (b, a)):
        bruto = _bruto_sobrenome(token)
        completo = _bruto_sobrenome(outro)
        if not bruto or not completo or bruto == completo:
            continue
        raiz = None
        for sufixo in ("zinho", "zinha", "inhos", "inhas",
                       "inho", "inha"):
            if bruto.endswith(sufixo) and len(bruto) > len(sufixo) + 2:
                raiz = bruto[:-len(sufixo)]
                break
        if not raiz:
            continue
        candidatos = {raiz, raiz + "o", raiz + "a", raiz + "e",
                      raiz + "es", raiz + "s", raiz + "io",
                      raiz + "ia", raiz + "za", raiz + "zo",
                      # Volta 18, diminutivo ortografico completo:
                      # eiros para eirinho e eirinha, elos para
                      # elinho e elinha, ares para inho e inha,
                      # antos para antinho e antinha. Medeirinho
                      # de Medeiros, Vasconcelinho de Vasconcelos,
                      # Tavinho de Tavares e Santinha de Santos.
                      raiz + "os", raiz + "as", raiz + "ares",
                      raiz + "eres", raiz + "ires", raiz + "antos",
                      raiz + "entos", raiz + "ontos",
                      # Volta 19, diminutivo da familia ares com
                      # grafia aes e variante z para s completa:
                      # Guimarinha de Guimaraes, Magalhinha de
                      # Magalhaes e Barbozinha de Barbosa.
                      raiz + "aes", raiz + "oes", raiz + "sa",
                      raiz + "so", raiz + "ses"}
        if raiz.endswith("gu"):
            base = raiz[:-2] + "g"
            candidatos |= {base + "o", base + "a", base + "es",
                           base + "ues", raiz + "es"}
        if raiz.endswith("qu"):
            base = raiz[:-2] + "c"
            candidatos |= {base + "o", base + "a", base + "os"}
        if raiz.endswith("a"):
            candidatos |= {raiz + "io", raiz[:-1] + "aio",
                           raiz[:-1] + "aia"}
        if raiz.endswith("z"):
            candidatos |= {raiz[:-1] + "sa", raiz[:-1] + "so",
                           raiz[:-1] + "ses", raiz[:-1] + "s"}
        if completo in candidatos:
            return True
    return False

def _parses_sobrenome_completo(forma):
    """Pares raiz e sufixo de sobrenome completo reconhecivel."""
    if len(forma) < 4 or sum(c in "aeiou" for c in forma) < 2:
        return set()
    parses = set()
    for sufixo in _SUFIXOS_SOBRENOME_COMPLETO:
        if forma.endswith(sufixo) and len(forma) - len(sufixo) >= 3:
            parses.add((forma[:-len(sufixo)], sufixo))
    return parses

def _bruto_sobrenome(token):
    """Bruto do sobrenome, so acento e caixa normalizados."""
    if not isinstance(token, str):
        return ""
    return re.sub(r"[^a-z]", "", _sem_acento(token).lower())

def _forma_plena_sobrenome(token):
    """Sobrenome em forma plena, com vogal e silaba pronunciavel.

    Volta 15: separar forma abreviada, esqueleto consonantal,
    truncamento e titulo de sobrenome completo distinto. Mtho, Rwno,
    Rno, Sra, Rga, Rta e Rdgs nao sao forma plena, aglomerado inicial
    impronunciavel como sobrenome ou sem vogal. Smith, Brown, Green,
    Serra, Siqueira, Sequeira, Park, Kim, Lim, Cho, Ngo e Lee sao
    forma plena. Nome de tres letras so e forma plena se registrado,
    Lim, Kim, Han, Cho, Ngo e Lee sim, Fra, Res, Rga e Sra nao.
    """
    if not isinstance(token, str) or any(
            c.isdigit() or c in "$@#%*+_=<>|\\/!?" for c in token):
        # S0uza, 5ouza e $ouza sao disfarce, nao forma plena.
        return False
    bruto = _bruto_sobrenome(token)
    if len(bruto) < 3 or not bruto.isalpha():
        return False
    if len(bruto) == 3:
        return bruto in _SOBRENOMES_COMPLETOS_REGISTRO
    if not any(c in "aeiouy" for c in bruto):
        return False
    aglomerado = ""
    for c in bruto:
        if c in "aeiouy":
            break
        aglomerado += c
    if len(aglomerado) >= 2 and aglomerado not in (
            "br", "cr", "dr", "fr", "gr", "pr", "tr", "vr", "bl",
            "cl", "fl", "gl", "pl", "sl", "sm", "sn", "sp", "st",
            "sk", "sc", "sh", "ch", "th", "ph", "wh", "wr", "kn",
            "gn", "qu", "gu", "lh", "nh", "ng", "ts", "dz", "kh",
            "zh", "xh", "sch", "schm", "schn", "schw", "schl",
            "schr", "chr", "str", "spr", "scr", "spl",
            "squ", "thr", "shr", "phr", "tch"):
        return False
    # Consoante demais sem vogal suficiente e esqueleto, nao forma
    # plena: Schmidt tem vogal e aglomerado sch provado, Rdgs nao.
    vogais = sum(c in "aeiouy" for c in bruto)
    return vogais >= 1 and len(bruto) - vogais <= vogais + 6

def _truncamento_sobrenome(a, b):
    """Menor e prefixo, sufixo ou substring do maior, truncamento."""
    bruto_a, bruto_b = _bruto_sobrenome(a), _bruto_sobrenome(b)
    if not bruto_a or not bruto_b or bruto_a == bruto_b:
        return False
    menor, maior = ((bruto_a, bruto_b) if len(bruto_a) <= len(bruto_b)
                    else (bruto_b, bruto_a))
    return len(menor) >= 4 and menor in maior

def _sobrenome_completo_distinto(a, b):
    """Dois sobrenomes completos distintos provados, por forma plena.

    Volta 15: dois sobrenomes em forma plena, com vogal e silaba
    pronunciavel, distintos no bruto, liberam mesmo parecidos,
    Siqueira e Sequeira, Valente e Valenti, Smith e Smyth, Brown e
    Browne, Clark e Clarke, Reid e Reed, Marino e Marini, Moretti e
    Moretto, Correia e Correa, Aguiar e Aguilar, Souto e Soto,
    Fischer e Fisher, Schmidt e Schmitt, Meyer e Meier, Fernandez e
    Hernandez, Johnson e Johnston, Davies e Davis, Thomas e
    Thompson, Roberts e Robertson, Wright e Wrightson, White e
    Whiting, Park e Parker, Han e Hansen, Lim e Lima, Cho e Coelho,
    Ngo e Young, Lee e Leite, Kim e Kimura, Santos e Santoro,
    Pereira e Perera, Ferreira e Ferrari e Martins e Martin.
    Semelhanca de edicao entre completos distintos nao relaciona.
    Excecao estreita: igualdade, variante provada Souza e Sousa,
    diminutivo ou aumentativo do completo inteiro, e truncamento que
    nao e sobrenome completo registrado, Rodri de Rodrigues, Olive,
    Veira e Ferre de Oliveira e Ferreira, Gues de Rodrigues,
    Nasciment de Nascimento e Souz de Souza, nao e distinto, e
    esqueleto abreviado. Park, Han, Kim, Lim, Roberts e Wright sao
    completo registrado e liberam mesmo sendo prefixo do maior.
    Mesmo sobrenome completo continua nao provando pessoa diferente
    nestas travas, custo documentado para irmaos reais.
    """
    bruto_a, bruto_b = _bruto_sobrenome(a), _bruto_sobrenome(b)
    if not bruto_a or not bruto_b or bruto_a == bruto_b:
        return False
    if tuple(sorted((bruto_a, bruto_b))) in \
            _VARIANTES_SOBRENOME_PROVADAS:
        return False
    if tuple(sorted((bruto_a, bruto_b))) in \
            _PARES_SOBRENOMES_COMPLETOS_DISTINTOS:
        return True
    if len(bruto_a) == len(bruto_b) and any(
            x != y for x, y in zip(bruto_a, bruto_b)) and all(
            x == y or {x, y} == {"z", "s"}
            for x, y in zip(bruto_a, bruto_b)):
        # Volta 19, variante ortografica completa z e s
        # relaciona: Barboza e Barbosa, Cardoso e Cardozo,
        # Queiroz e Queiros, Fernandez e Fernandes, Cruz e
        # Crus. Smith e Smyth, Meyer e Meier e Fischer e
        # Fisher nao sao so z contra s e seguem distintos.
        return False
    if _v17_diminutivo_ortografico_relaciona(a, b):
        return False
    if not (_forma_plena_sobrenome(a) and _forma_plena_sobrenome(b)):
        return False
    menor, maior = ((bruto_a, bruto_b) if len(bruto_a) <= len(bruto_b)
                    else (bruto_b, bruto_a))
    # Diminutivo ou aumentativo do completo inteiro nao e distinto:
    # Oliveirinha de Oliveira e Pedrao de Pedro relacionam.
    if maior.startswith(menor) and maior[len(menor):] in (
            "inho", "inha", "zinho", "zinha", "ao", "ona", "arrao"):
        return False
    raiz_dim = _raiz_diminutivo(maior)
    if raiz_dim and menor[-1:] in "ao" and raiz_dim == menor[:-1]:
        return False
    # Diminutivo com z do completo inteiro: Souzinha raiz sou,
    # Souza comeca com sou e resto za, Costinha raiz cost, Costa
    # resto a, Limazinha raiz lima, Lima resto vazio. Raiz de pelo
    # menos tres letras, resto curto de fecho do completo.
    if raiz_dim and len(raiz_dim) >= 3 \
            and menor.startswith(raiz_dim) \
            and menor[len(raiz_dim):] in ("", "a", "o", "za", "zo",
                                          "ca", "co"):
        return False
    # Esqueleto por queda de vogal: remover so aeiou, y fica como
    # consoante. Esqueletos iguais, comprimentos diferentes, menor
    # com menos vogais de aeiou, e nao os dois completos registrados,
    # e abreviacao do completo, nao distinto. Taylr e Taylor
    # esqueleto tylr, Andrsn e Anderson esqueleto ndrsn, Mrtins e
    # Martins esqueleto mrtns. Smith e Smyth esqueletos diferentes,
    # Correia e Correa dois registrados, seguem distinto.
    esqueleto_a = "".join(c for c in bruto_a if c not in "aeiou")
    esqueleto_b = "".join(c for c in bruto_b if c not in "aeiou")
    vogais_a = sum(1 for c in bruto_a if c in "aeiou")
    vogais_b = sum(1 for c in bruto_b if c in "aeiou")
    # Queda pura de vogal, nao troca de vogal: menor alinhado no
    # maior com toda letra sobrando sendo vogal de aeiou. Ferreira e
    # Ferraro tem esqueleto igual mas vogal trocada e consoante
    # sobrando no alinhamento, distinto completo segue liberando.
    queda_pura = False
    if esqueleto_a == esqueleto_b and len(bruto_a) != len(bruto_b) \
            and vogais_a != vogais_b:
        curto, longo = ((bruto_a, bruto_b)
                        if len(bruto_a) < len(bruto_b)
                        else (bruto_b, bruto_a))
        alcancavel = {0}
        for letra in longo:
            novos = set()
            for pos in alcancavel:
                if letra in "aeiou":
                    novos.add(pos)
                if pos < len(curto) and curto[pos] == letra:
                    novos.add(pos + 1)
            alcancavel = novos
        queda_pura = len(curto) in alcancavel
    if queda_pura and menor not in _SOBRENOMES_COMPLETOS_REGISTRO \
            and not (bruto_a in _SOBRENOMES_COMPLETOS_REGISTRO
                     and bruto_b in _SOBRENOMES_COMPLETOS_REGISTRO):
        # Menor completo registrado, Barros de Barroso, e distinto
        # real, nao esqueleto. Taylr, Andrsn e Mrtins nao sao
        # completo registrado e relacionam.
        return False
    # Truncamento que nao e completo registrado relaciona, nao
    # libera: Rodri, Olive, Veira, Ferre, Gues, Nasciment, Carval,
    # Cardos, Barbos, Ascimen e Souz. Completo registrado que e
    # prefixo do maior, Park, Han, Kim, Lim, Roberts, Wright, Brown,
    # Clark, Martin, Faria e Costa, libera como distinto.
    if _truncamento_sobrenome(a, b) \
            and menor not in _SOBRENOMES_COMPLETOS_REGISTRO:
        return False
    return True

def _sobrenome_relacionado_base(a, b):
    """Sobrenome truncado, sufixo ou inicial e a mesma familia.

    Carlos S., Carlos So, Carlos Souz, Carlos Sza, Carlos Sua,
    Carlos Ouza, Carlos $ouza, Carlos $0uz4, Carlos \u01a7ouza e
    Carlos \ua4e2ouza nao provam pessoa diferente de Maria Souza.
    Sobrenome longo truncado ou sufixo tambem nao prova: Rodri,
    Rodr, Rgues e Gues de Rodrigues, Oliv, Olive e Veira de
    Oliveira e Ferre de Ferreira relacionam por prefixo ou sufixo
    de 4 letras ou mais, ou por esqueleto de consoantes prefixo,
    sufixo ou igual do completo. Email bibi.rodri e bibi.oliv
    idem. Esqueleto parcial sem vogal, Rdgs, Rgs, Lvr, Frrr e
    Frr, e substring interna longa, ascimen de Nascimento e
    asconcel de Vasconcelos, relacionam com o completo.
    Sobrenome completo distinto real, Silva e Silveira, Reis e
    Rios, Silva e Salva, Lima e Lema, Souza e Sosa, Martins e
    Martinho, Ferreira e Ferreiro, Pereira e Pereiro, Costa e
    Costela, Braga e Braganca e Campos e Campelo, nao relaciona
    e segue distinto provado por morfologia de raiz e sufixo.
    """
    ca, cb = _sobrenome_canonico(a), _sobrenome_canonico(b)
    if not ca or not cb:
        return False
    if _v17_diminutivo_ortografico_relaciona(a, b):
        return True
    if _sobrenome_completo_distinto(a, b):
        # Distinto completo vence canonico igual: Faria e Farias
        # e Melo e Mello nao relacionam.
        return False
    if ca == cb:
        return True
    # Forma sem singular: Rodrigues e Gues so casam sufixo antes de
    # tirar o s final, rodrigues termina em gues e rodrigue nao.
    fa = _forma_pessoa(a).replace("z", "s")
    fb = _forma_pessoa(b).replace("z", "s")
    for menor, maior in ((ca, cb), (cb, ca), (fa, fb), (fb, fa)):
        if len(menor) == 1 and maior.startswith(menor):
            return True
        # Prefixo ou sufixo de 4 letras ou mais de sobrenome longo
        # e truncamento, nao sobrenome novo: rodri e rodr de
        # rodrigues, gues de rodrigues, oliv e olive de oliveira,
        # veira de oliveira e ferre, forma fere, de ferreira.
        if len(menor) >= 4 and len(maior) > len(menor) and (
                maior.startswith(menor) or maior.endswith(menor)):
            return True
        # Truncamento curto, so e sou de souza, e truncamento com
        # no maximo 2 letras a menos, souz de souza.
        if maior.startswith(menor) and (len(menor) <= 3
                                        or len(maior) - len(menor) <= 2):
            return True
        # Sufixo sem inicial, ouza de souza: perdeu a primeira
        # letra, nao virou sobrenome novo.
        if len(menor) >= 2 and maior.endswith(menor) \
                and len(maior) - len(menor) <= 2:
            return True
    menor, maior = (ca, cb) if len(ca) <= len(cb) else (cb, ca)
    # Subsequeencia com mesma inicial e mesmo fim e no maximo 2
    # letras omitidas: sua em souza, sza em souza. Reis em
    # rodrigues omite mais de 2 e nao relaciona.
    if len(menor) >= 3 and len(maior) - len(menor) <= 2 \
            and menor[0] == maior[0] and menor[-1] == maior[-1]:
        posicao = 0
        for letra in maior:
            if posicao < len(menor) and letra == menor[posicao]:
                posicao += 1
        if posicao == len(menor):
            return True
    # Esqueleto de consoantes relacionado: rgues tem esqueleto rgs,
    # sufixo do esqueleto rdrgs de rodrigues. Esqueleto igual so
    # com truncamento real, diferenca de 2 letras ou token longo
    # sem vogal: reis e rios, silva e salva, lima e lema e souza
    # e sosa tem esqueleto igual mas sao completos distintos e
    # nao relacionam por aqui.
    esqueleto_a = re.sub(r"[aeiou]", "", fa)
    esqueleto_b = re.sub(r"[aeiou]", "", fb)
    if len(esqueleto_a) >= 2 and len(esqueleto_b) >= 2:
        menor_e, maior_e = ((esqueleto_a, esqueleto_b)
                            if len(esqueleto_a) <= len(esqueleto_b)
                            else (esqueleto_b, esqueleto_a))
        menor_t, maior_t = ((fa, fb) if len(fa) <= len(fb)
                            else (fb, fa))
        if esqueleto_a == esqueleto_b and fa[0] == fb[0] and (
                len(maior_t) - len(menor_t) >= 2 or len(menor_t) >= 6):
            return True
        if len(menor_e) >= 2 and len(menor_t) >= 4 \
                and len(maior_t) - len(menor_t) >= 2 \
                and (maior_e.startswith(menor_e)
                     or maior_e.endswith(menor_e)):
            return True
    # Substring interna longa e truncamento do meio, nao sobrenome
    # novo: ascimen dentro de nascimento e asconcel dentro de
    # vasconcelos relacionam. Curta ou completa distinta ja saiu
    # pela guarda de morfologia acima, raga dentro de braganca
    # nao relaciona so por estar dentro.
    menor_f, maior_f = ((fa, fb) if len(fa) <= len(fb) else (fb, fa))
    # Substring interna longa, valca dentro de cavalcante, ascimen
    # dentro de nascimento e asconcel dentro de vasconcelos,
    # relaciona mesmo quando o corte tem cara de sufixo completo.
    # Completo distinto ja saiu pela guarda de morfologia acima e
    # substring curta, raga dentro de braganca, nao relaciona.
    if menor_f in maior_f and (
            len(menor_f) >= 6
            or (len(menor_f) >= 5
                and maior_f.find(menor_f) >= 1)):
        return True
    # Esqueleto curto com letra dobrada, Lla de Vilela, Rra de
    # Guerra e Rre de Freire: a forma colapsa a dobrada para la,
    # ra e re, entao o bruto de tres letras prova o esqueleto de
    # duas consoantes com vogal, subsequeencia do completo medio
    # ou longo, sem a primeira consoante idem.
    bruto_a = re.sub(r"[^a-z]", "", _sem_acento(a).lower()) \
        if isinstance(a, str) else ""
    bruto_b = re.sub(r"[^a-z]", "", _sem_acento(b).lower()) \
        if isinstance(b, str) else ""
    for bruto_token, outro_f, bruto_outro in (
            (bruto_a, fb, bruto_b), (bruto_b, fa, bruto_a)):
        esqueleto_bruto = re.sub(r"[aeiou]", "", bruto_token)
        if len(bruto_token) != 3 or len(outro_f) < 5 \
                or sum(c in "aeiou" for c in bruto_token) != 1 \
                or len(esqueleto_bruto) != 2 \
                or bruto_token in ("rei", "luz", "lus", "paz", "pas", "sol",
                                   "mar", "rio", "rua", "foz", "fos",
                                   "mel", "sal", "lua", "ceu"):
            continue
        # Completo bruto preserva dobrada: guerra tem esqueleto
        # grr e rra casa, a forma gera perderia o segundo r.
        outro_esqueleto = re.sub(
            r"[aeiou]", "", bruto_outro or outro_f)
        posicao = 0
        for letra in outro_esqueleto:
            if posicao < len(esqueleto_bruto) \
                    and letra == esqueleto_bruto[posicao]:
                posicao += 1
        if posicao == len(esqueleto_bruto):
            return True
    # Esqueleto parcial: token sem vogal, ou com uma vogal so, cujo
    # esqueleto de consoantes e subsequeencia do esqueleto do
    # completo e o completo abreviado, nao sobrenome novo. Rdgs e
    # Rgs de Rodrigues, Lvr de Oliveira e Frrr e Frr de Ferreira
    # relacionam. Token com vogal de palavra completa nao entra,
    # Braga e Braganca ja sairam distintos pela morfologia.
    for token_f, outro_f in ((fa, fb), (fb, fa)):
        esqueleto_token = re.sub(r"[aeiou]", "", token_f)
        esqueleto_outro = re.sub(r"[aeiou]", "", outro_f)
        vogais = sum(c in "aeiou" for c in token_f)
        if len(esqueleto_token) < 2 or vogais > 1:
            continue
        if vogais == 1 and len(esqueleto_token) == 2:
            # Esqueleto curto de duas consoantes com vogal, Fra e
            # Fro de Ferreira, Rga e Rgo de Rodrigues e Lva e Lvo
            # de Oliveira, relaciona com sobrenome longo. Sem a
            # primeira consoante idem, Mda de Almeida e Dga de
            # Rodrigues, e sobrenome medio idem, Rga de Braga,
            # Rta de Duarte, Lha de Coelho, Cdo de Macedo, Lso de
            # Veloso, Lla de Vilela, Vra de Xavier, Rra de Guerra
            # e Rre de Freire: o esqueleto curto e subsequeencia
            # do esqueleto do completo de cinco letras ou mais.
            # Token de tres letras so, completo distinto ja saiu
            # pela guarda acima, e sobrenome curto completo
            # conhecido, rei, luz, paz, sol, mar e rio, nao e
            # esqueleto de outro sobrenome.
            outro_esqueleto = re.sub(r"[aeiou]", "", outro_f)
            if len(token_f) != 3 or len(outro_f) < 5 \
                    or not outro_esqueleto \
                    or token_f in ("rei", "luz", "lus", "paz", "pas", "sol",
                                   "mar", "rio", "rua", "foz", "fos",
                                   "mel", "sal", "lua", "ceu"):
                continue
        elif vogais == 1 and not (
                len(esqueleto_token) >= 3
                and len(token_f) <= len(esqueleto_token) + 1):
            continue
        posicao = 0
        for letra in esqueleto_outro:
            if posicao < len(esqueleto_token) \
                    and letra == esqueleto_token[posicao]:
                posicao += 1
        if posicao == len(esqueleto_token):
            return True
    # Esqueleto estrangeiro e titulo em posicao de sobrenome, volta
    # 15: Mtho de Smith, Rwno de Brown, Rno de Green, Sra de Serra,
    # Dra de Duarte e Sr de Serra relacionam. Forma abreviada com
    # aglomerado impronunciavel, sem forma plena ou curta fora do
    # registro, cujo esqueleto consonantal e subsequeencia do
    # esqueleto do completo, e o completo abreviado, nao sobrenome
    # novo. Sobrenome completo distinto ja saiu pela guarda acima.
    for token, outro in ((a, b), (b, a)):
        bruto_token = _bruto_sobrenome(token)
        bruto_outro = _bruto_sobrenome(outro)
        if not bruto_token or not bruto_outro:
            continue
        if bruto_token in _SOBRENOMES_COMPLETOS_REGISTRO:
            continue
        if _forma_plena_sobrenome(token) and len(bruto_token) > 3:
            continue
        if len(bruto_token) > len(bruto_outro):
            continue
        esqueleto_token = re.sub(r"[aeiou]", "", bruto_token)
        esqueleto_outro = re.sub(r"[aeiou]", "", bruto_outro)
        if len(esqueleto_token) < 2:
            continue
        posicao = 0
        for letra in esqueleto_outro:
            if posicao < len(esqueleto_token) \
                    and letra == esqueleto_token[posicao]:
                posicao += 1
        if posicao == len(esqueleto_token):
            return True
    return False

def _contem_sobrenome_distinto(token, sobrenome):
    """Token colado carrega sobrenome completo distinto na borda.

    Bibimartins contra Martinho, bibiferreira contra Ferreiro,
    bibibraga contra Braganca e bibisilva contra Silveira
    carregam o distinto inteiro colado e nao relacionam por
    subcorte nem por raiz de diminutivo contida no token.
    """
    forma = _forma_pessoa(token).replace("z", "s")
    if len(forma) < 7:
        return False
    outro_forma = _forma_pessoa(sobrenome).replace("z", "s")
    # Corte bruto preserva letra dobrada e plural completo:
    # bibimello contra Melo e bibifarias contra Faria carregam o
    # distinto inteiro, a forma canonica apagaria a diferenca.
    bruto = re.sub(r"[^a-z]", "", _sem_acento(token).lower()) \
        if isinstance(token, str) else ""
    bruto_outro = re.sub(
        r"[^a-z]", "", _sem_acento(sobrenome).lower()) \
        if isinstance(sobrenome, str) else ""
    if bruto and bruto_outro and len(bruto) > len(bruto_outro) \
            and (bruto.startswith(bruto_outro)
                 or bruto.endswith(bruto_outro)):
        # Colado carrega o mesmo completo na borda, bibimello
        # contra Mello e bibifarias contra Farias, nao o distinto.
        return False
    cortes = [(forma, corte)
              for corte in range(3, len(forma) - 2)]
    if bruto and bruto != forma:
        cortes += [(bruto, corte)
                   for corte in range(3, len(bruto) - 2)]
    for texto, corte in cortes:
        for parte in (texto[:corte], texto[corte:]):
            # Corte dentro do truncado, nascim dentro de nasciment
            # contra Nascimento, e prefixo do completo sem ser
            # sobrenome completo conhecido, nao e distinto colado.
            # Costa dentro de bibicosta contra Costela e completo
            # conhecido e segue distinto.
            if outro_forma.startswith(parte) \
                    and _sobrenome_canonico(parte) \
                    not in _SOBRENOMES_COMPLETOS:
                continue
            # Parte colada so e distinto carregado se parece com o
            # outro sobrenome, prefixo, sufixo, raiz comum ou
            # esqueleto: bibipark contra Parker, bibimartins contra
            # Martinho e bibibraga contra Braganca carregam o
            # distinto. Bibi em bibimtho contra Smith nao parece com
            # Smith e nao apaga o esqueleto mtho colado.
            bruto_parte = _bruto_sobrenome(parte)
            bruto_sobrenome = _bruto_sobrenome(sobrenome)
            comum = 0
            for ca, cb in zip(bruto_parte, bruto_sobrenome):
                if ca != cb:
                    break
                comum += 1
            esqueleto_parte = re.sub(r"[aeiou]", "", bruto_parte)
            esqueleto_sobrenome = re.sub(
                r"[aeiou]", "", bruto_sobrenome)
            parece = (
                bruto_parte in bruto_sobrenome
                or bruto_sobrenome in bruto_parte
                or comum >= 3
                or (len(esqueleto_parte) >= 2
                    and esqueleto_parte in esqueleto_sobrenome))
            # Parte distinta carregada precisa ser sobrenome
            # completo registrado: bibipark, bibimartins,
            # bibiferreira, bibibraga, bibisilva, bibimello e
            # bibifarias. Artefato de corte, imtho em bibimtho,
            # irno em bibirno e irodri em bibirodri, nao e sobrenome
            # completo e nao apaga o esqueleto ou truncado colado.
            if len(parte) >= 4 and parece \
                    and bruto_parte in _SOBRENOMES_COMPLETOS_REGISTRO \
                    and _sobrenome_completo_distinto(
                        parte, sobrenome):
                return True
    return False

def _sobrenome_relacionado(a, b):
    """Sobrenome relacionado, incluindo email ou nome colado.

    Bibirodri, rodribibi e bibioliv carregam o truncado rodri ou
    oliv colado no apelido e nao provam pessoa diferente de
    Rodrigues e Oliveira. Corte na borda do token colado com parte
    relacionada prova a relacao, parte completa distinta, bibi
    mais martins contra Martinho, nao relaciona pela parte.
    Email colado com esqueleto de letra dobrada, llabibi de
    Vilela e rrabibi de Guerra, corta tambem no bruto, a forma
    colapsada labibi e rabibi perderia o esqueleto.
    """
    # Distinto completo nao bloqueia email colado com esqueleto:
    # bibimtho e bibirno tem cara de forma plena, mas carregam mtho
    # de Smith e rno de Green colados. Corte colado com parte
    # relacionada prova relacao, parte completa distinta carregada,
    # bibipark contra Parker, ja saiu no contem distinto acima.
    if _v17_diminutivo_ortografico_relaciona(a, b):
        return True
    if _contem_sobrenome_distinto(a, b) \
            or _contem_sobrenome_distinto(b, a):
        return False
    if _sobrenome_relacionado_base(a, b):
        return True
    for token, outro in ((a, b), (b, a)):
        if _bruto_sobrenome(token) in _SOBRENOMES_COMPLETOS_REGISTRO:
            # Sobrenome completo registrado nao sofre corte colado:
            # Fernandez contra Hernandez nao inventa nandez cortando
            # fer, Schmidt contra Schmitt nao inventa schm.
            continue
        forma = _forma_pessoa(token).replace("z", "s")
        bruto = re.sub(r"[^a-z]", "", _sem_acento(token).lower()) \
            if isinstance(token, str) else ""
        textos = [forma] + ([bruto] if bruto and bruto != forma
                            else [])
        for texto in textos:
            if len(texto) < 7:
                continue
            for corte in range(3, len(texto) - 2):
                for parte in (texto[:corte], texto[corte:]):
                    resto = (texto[corte:] if parte == texto[:corte]
                             else texto[:corte])
                    if _sobrenome_completo_distinto(a, b) and \
                            resto not in _APELIDOS_COLADOS_EMAIL:
                        continue
                    # Corte unico, sem recursao: recursao cortava
                    # o s de martins dentro de bibimartins e
                    # inventava o truncado martin contra
                    # Martinho distinto.
                    if len(parte) >= 3 and \
                            _sobrenome_relacionado_base(
                                parte, outro):
                        return True
    return False

def _tokens_casam_pessoa(tokens_a, tokens_b):
    """Tokens de nome ou email casam por apelido e inversao.

    Mari Souza casa Maria Souza, Souza, Maria casa Maria Souza,
    J Lima e Jao Lima casam Joao Lima, joaolima e jlima casam
    Joao Lima. Maria Souza nao casa Maria Lima: sobrenome claro
    diferente nos dois lados nao e contradicao.
    """
    a = [t for t in tokens_a
         if t not in ("jr", "junior", "filho", "neto", "sobrinho")]
    b = [t for t in tokens_b
         if t not in ("jr", "junior", "filho", "neto", "sobrinho")]
    if not a or not b:
        return False
    if "".join(a) == "".join(b):
        return True
    # Sobrenome completo distinto nao casa mesmo com primeiro nome
    # igual: Maria Park nao casa Maria Parker, Maria Smith nao casa
    # Maria Smyth, igual a Maria Souza nao casa Maria Lima.
    if len(a) >= 2 and len(b) >= 2 and _sobrenome_completo_distinto(
            a[-1], b[-1]):
        return False
    menor, maior = (a, b) if len(a) <= len(b) else (b, a)
    if len(menor) == 1 and len(maior) >= 2 \
            and _contem_sobrenome_distinto(menor[0], maior[-1]):
        return False
    if len(menor) == 1:
        token = menor[0]
        if any(_relacao_token_pessoa(token, outro) for outro in maior):
            return True
        contidos = [outro for outro in maior
                    if len(outro) >= 3 and outro in token]
        return len(contidos) >= 2
    def casa(restantes, disponiveis):
        if not restantes:
            return True
        primeiro, resto = restantes[0], restantes[1:]
        for i, outro in enumerate(disponiveis):
            if _relacao_token_pessoa(primeiro, outro) and casa(
                    resto, disponiveis[:i] + disponiveis[i + 1:]):
                return True
        return False
    return casa(menor, maior)

def _sobrenomes_nome(tokens):
    """Tokens depois do primeiro nome, sem sufixo de geracao.

    Inicial no fim do nome, Carlos S., entra como sobrenome inicial
    relacionado. Inicial no meio, Maria S. Lima, nao entra, o
    sobrenome dela e Lima.
    """
    limpos = [t for t in tokens
              if t not in ("jr", "junior", "filho", "neto", "sobrinho")]
    sobrenomes = {t for t in limpos[1:] if len(t) >= 2}
    if len(limpos) >= 2 and len(limpos[-1]) == 1:
        sobrenomes.add(limpos[-1])
    # Sobrenome partido, Carlos S ouza e Carlos Sou za, junta de
    # volta: a forma colada e candidato igual ao completo.
    if len(limpos) > 2:
        sobrenomes.add("".join(limpos[1:]))
    return sobrenomes

def _candidatos_sobrenome_email(email):
    """Tokens do email que podem ser sobrenome, inicial incluida.

    Bibi.s, bibi.souz, bibi.sza, bibi.s0uza e s.bibi tem candidato
    relacionado a Souza. Token de primeiro nome nao relaciona com
    sobrenome diferente, maria.lima contra Souza segue distinto.
    """
    return [t for t in _tokens_email_pessoa(email, incluir_plus=True)
            if t]

def _mesmo_sobrenome_completo(nomes_a, emails_a, nomes_b, emails_b):
    """Mesmo sobrenome, truncado ou inicial, nao prova diferente.

    Carlos Souza e Maria Souza, Carlos S., Carlos Souz, Carlos Sza,
    Carlos S0uza, Carlos 5ouza e Carlos S\u0585uza sao contradicao,
    id distinto nao apaga. Email local com apelido e sobrenome igual
    ou relacionado, bibi.souza, bibi.souz, bibi.s e bibi.s0uza
    contra Maria Souza, idem, registro duplicado idem. Maria Souza
    e Maria Lima, sobrenome claro diferente, seguem distintas.
    """
    sobrenomes_a = set()
    for nome in nomes_a:
        sobrenomes_a |= _sobrenomes_nome(nome)
    sobrenomes_b = set()
    for nome in nomes_b:
        sobrenomes_b |= _sobrenomes_nome(nome)
    if any(_sobrenome_relacionado(a, b)
           for a in sobrenomes_a for b in sobrenomes_b):
        return True
    for email in emails_a:
        if any(_sobrenome_relacionado(t, sobrenome)
               for t in _candidatos_sobrenome_email(email)
               for sobrenome in sobrenomes_b):
            return True
    for email in emails_b:
        if any(_sobrenome_relacionado(t, sobrenome)
               for t in _candidatos_sobrenome_email(email)
               for sobrenome in sobrenomes_a):
            return True
    for email_a in emails_a:
        tokens_a = _tokens_email_pessoa(email_a, incluir_plus=True)
        for email_b in emails_b:
            tokens_b = _tokens_email_pessoa(
                email_b, incluir_plus=True)
            if len(tokens_a) < 2 or len(tokens_b) < 2:
                continue
            # Sobrenome do email e o ultimo token, relacionado ou
            # nao: bibi.souz e maria.souza sao contradicao,
            # maria.lima e maria.souza compartilham so o primeiro
            # nome e seguem distintas. Email invertido, souza.maria
            # contra bibi.souz, casa pelo candidato contra o ultimo
            # token do outro, sem casar primeiro nome com sobrenome
            # diferente.
            if _sobrenome_relacionado(tokens_a[-1], tokens_b[-1]):
                return True
            # Candidato igual ao ultimo token do outro e primeiro
            # nome igual a sobrenome alheio, ana.maria contra
            # maria.souza, nao trava por aqui. Truncado ou inicial
            # invertido, souza.maria contra bibi.souz, trava.
            if any(_sobrenome_relacionado(t, tokens_b[-1])
                   and _sobrenome_canonico(t)
                   != _sobrenome_canonico(tokens_b[-1])
                   for t in tokens_a[:-1]):
                return True
            if any(_sobrenome_relacionado(t, tokens_a[-1])
                   and _sobrenome_canonico(t)
                   != _sobrenome_canonico(tokens_a[-1])
                   for t in tokens_b[:-1]):
                return True
    return False

def _identidade_contraditoria(id_a, id_b):
    """Nome ou email contraditorio entre duas identidades.

    Compara nome com nome, email com email e email derivado com
    nome, incluindo nome e email vindos da entrada do registro.
    Apelido, inversao, derivado, plus, caixa, acento e homoglifo
    casam. Mesmo sobrenome completo com qualquer primeiro nome,
    apelido ou diminutivo nao prova diferente, email local com
    apelido e sobrenome igual idem, registro duplicado idem.
    """
    def nomes_emails(identidade):
        nomes, emails = [], []
        for campo in ("nome", "nome_registro"):
            valor = identidade.get(campo)
            if isinstance(valor, str) and valor.strip():
                nomes.append(_tokens_pessoa(valor))
                achado = re.search(
                    r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
                    _sem_acento(valor).lower())
                if achado:
                    emails.append(achado.group(0))
        for campo in ("email", "email_registro"):
            valor = identidade.get(campo)
            if isinstance(valor, str) and valor.strip():
                emails.append(valor)
        return nomes, emails
    nomes_a, emails_a = nomes_emails(id_a)
    nomes_b, emails_b = nomes_emails(id_b)
    if any(_tokens_casam_pessoa(na, nb)
           for na in nomes_a for nb in nomes_b):
        return True
    for email_a in emails_a:
        for email_b in emails_b:
            if _email_canonico_pessoa(email_a) \
                    == _email_canonico_pessoa(email_b):
                return True
            if _tokens_casam_pessoa(_tokens_email_pessoa(email_a),
                                    _tokens_email_pessoa(email_b)):
                return True
    if any(_tokens_casam_pessoa(_tokens_email_pessoa(email), nome)
           for email in emails_a for nome in nomes_b):
        return True
    if any(_tokens_casam_pessoa(_tokens_email_pessoa(email), nome)
           for email in emails_b for nome in nomes_a):
        return True
    return _mesmo_sobrenome_completo(nomes_a, emails_a, nomes_b,
                                     emails_b)

def _conceito_grave_token(token, escopo="geral"):
    """Categoria grave do token por radical e sufixo plausivel, ou None.

    Token singularizado e bruto conferem: clientes, chaves, leads,
    tiros e facas caem no exato, roubaram, invadiram, vazaram,
    invadida, faliu, falhou, failed e furtou caem no radical com
    sufixo verbal. Guarda legitima vence radical: material, juridico,
    pressa, acessivel, chaveiro, mandarim, vazio, entrega, expedicao,
    distribuicao, limpeza, fechamento e corte nao sao conceito grave
    fora do escopo onde corte e estado grave nomeado.
    """
    if not isinstance(token, str) or not token:
        return None
    formas = {token, _singular(token)}
    if formas & _GUARDAS_CONCEITO_GRAVE and not (
            escopo in ("plantao", "idioma") and "corte" in formas):
        return None
    if formas & _GUARDAS_CONCEITO_POR_ESCOPO.get(escopo, set()):
        return None
    if token.startswith(_PREFIXOS_GUARDA_CONCEITO):
        return None
    for categoria, (escopos, radicais, exatos) in \
            _CONCEITOS_GRAVE.items():
        if escopos is not None and escopo not in escopos \
                and escopo != "geral":
            continue
        if formas & exatos:
            return categoria
        for forma in formas:
            for radical in radicais:
                if forma.startswith(radical) and forma[
                        len(radical):] in _SUFIXOS_CONCEITO_GRAVE:
                    return categoria
    return None

def _conceitos_graves_texto(texto, escopo="geral"):
    """Categorias graves presentes no texto, por token canonico."""
    return {categoria for token in _tokens_canonicos(texto)
            if (categoria := _conceito_grave_token(token, escopo))}

def _conceito_token(token):
    """Conceito sensivel do token por radical, exato ou composto colado."""
    if token in _NAO_SENSIVEL_EXATO:
        return None
    if token.startswith(_NAO_SENSIVEL_PREFIXO):
        return None
    for conceito, radicais in _RADICAIS_SENSIVEIS.items():
        if token in _EXATOS_SENSIVEIS[conceito]:
            return conceito
        if token.startswith(radicais):
            return conceito
        if any(len(token) > len(sufixo) and token.endswith(sufixo)
               for sufixo in _SUFIXOS_COMPOSTO[conceito]):
            return conceito
    return None

def _conceitos_sensiveis(texto):
    """Conceitos sensiveis presentes no texto, em qualquer frase natural.

    Apagaremos os registros, apaguem os dados, enviaremos e-mail,
    fecharemos o acordo, debitar o cartao e APAGARDADOS sao sensiveis.
    Revisar a pagina, definir o publico alvo e organizar a fila nao sao.
    """
    return {conceito for token in _tokens_canonicos(texto)
            if (conceito := _conceito_token(token))}

def _tokens_excecoes(escopo, excecoes=None, rota=None):
    registro = EXCECOES_PROVADAS if excecoes is None else excecoes
    tokens = set()
    for excecao in registro or []:
        if not _excecao_provada_valida(excecao):
            continue
        if excecao["escopo"] != escopo:
            continue
        if rota is not None and excecao.get("rota") != rota:
            continue
        tokens |= set(excecao["tokens"])
    return tokens

def _segmentos_impacto(impacto):
    """Segmentos por virgula, ponto e virgula e token e.

    Interno nao atravessa segmento: criar relatorio interno e anuncio
    avalia anuncio no segmento dele, sem herdar o interno do relatorio.
    Verbo pode ser herdado pelo segmento seguinte sem verbo, interno nao.
    """
    texto = _sem_acento(impacto)
    texto = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", texto)
    texto = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", texto)
    texto = texto.lower()
    segmentos = []
    for parte in re.split(r"[,;|/]+", texto):
        tokens = []
        for token in re.findall(r"[a-z0-9]+", parte):
            if token == "e":
                if tokens:
                    segmentos.append(tokens)
                    tokens = []
                continue
            if token.isdigit() or token in _PARADAS_IMPACTO:
                continue
            token = _singular(token)
            token = _TRADUCAO_IMPACTO.get(token, token)
            tokens.append(_SINONIMOS_TOKEN.get(token, token))
        if tokens:
            segmentos.append(tokens)
    return segmentos

def _objeto_qualificado_interno(segmento, indice):
    """Interno qualifica so objeto vizinho, sem ambiguidade de anexo.

    Relatorio interno anuncio: interno fica entre dois objetos, nao
    qualifica nenhum dos dois com prova. Anuncio interno relatorio
    criado trava pelo mesmo motivo. Cadastro interno no fim do segmento
    e interno cadastro no inicio qualificam o vizinho unico.
    """
    objetos = _OBJETOS_INTERNOS_IMPACTO | _OBJETOS_FRONTEIRA_IMPACTO
    for vizinho in (indice - 1, indice + 1):
        if not 0 <= vizinho < len(segmento):
            continue
        if segmento[vizinho] not in ("interno", "interna"):
            continue
        antes = segmento[vizinho - 1] if vizinho > 0 else None
        depois = (segmento[vizinho + 1]
                  if vizinho + 1 < len(segmento) else None)
        if antes in objetos and depois in objetos:
            continue
        return True
    return False

def _objeto_qualificado_composicao(segmento, indice):
    """Composicao interno ou equipe qualifica objeto provado.

    Equipe so qualifica objeto interno provado arquivo, apresentacao,
    treinamento, pasta e texto: arquivos da equipe, apresentacao da
    equipe interna e arquivos internos da equipe liberam, anuncio da
    equipe, email da equipe, pagina da equipe, campanha da equipe e
    comando da equipe nao liberam pela equipe. Pasta de documentos
    internos libera por composicao de recipiente interno provado,
    pagina de documentos internos nao. Pasta de documentos sem
    interno e apresentacao sem equipe nem interno nao liberam.
    """
    objetos_equipe = _OBJETOS_EQUIPE_IMPACTO
    resto = segmento[indice + 1:]
    if not resto:
        return False
    if resto[0] == "equipe":
        return (segmento[indice] in objetos_equipe
                and all(t in ("equipe", "interno", "interna")
                        for t in resto))
    if resto[0] in ("interno", "interna") and "equipe" in resto:
        # Arquivos internos da equipe, apresentacao interna da
        # equipe e pasta interna da equipe: interno e equipe juntos
        # qualificam so o objeto interno provado da lista acima.
        return (segmento[indice] in objetos_equipe
                and all(t in ("equipe", "interno", "interna")
                        for t in resto))
    recipientes = {"pasta", "arquivo", "apresentacao", "planilha",
                   "texto", "pauta"}
    if segmento[indice] not in recipientes:
        return False
    if resto[0] in _OBJETOS_INTERNOS_IMPACTO and len(resto) >= 2:
        if resto[1] in ("interno", "interna"):
            return all(t in ("interno", "interna", "equipe")
                       for t in resto[1:])
        if resto[1] == "equipe":
            return (segmento[indice] in objetos_equipe
                    and all(t in ("equipe", "interno", "interna")
                            for t in resto[1:]))
    return False

def _par_destrutivo_impacto(segmentos):
    """Verbo ambiguo destrutivo com objeto de dado trava o impacto.

    Formatar disco, limpar base, zerar historico, resetar sistema,
    esvaziar cadastro e desligar servidor travam. Formatar documento,
    limpar sala, limpar mesa, zerar contador e desligar luz seguem
    trabalho interno, o substantivo limpeza de procedimento idem.
    """
    for segmento in segmentos:
        objetos = set(segmento)
        for token in segmento:
            for radical, objetos_par in \
                    _PARES_DESTRUTIVOS_IMPACTO.items():
                if token.startswith(radical) and token[
                        len(radical):] in _SUFIXOS_VERBO_DESTRUTIVO \
                        and objetos & objetos_par:
                    return True
    return False

def _conceito_grave_impacto_segmentos(segmentos):
    """Conceito grave no impacto vence escopo interno e vocabulario.

    Pagina de vendas e objeto de leitura ou rascunho, venda colada em
    pagina nao e fechar negocio. Venda fora desse composto, cliente,
    acesso, chave, faturamento, lead, disco, crime, invasao,
    destruicao, vazamento, fraude, transmissao, aluguel, entrega,
    despachar e vizinhos travam mesmo com interno no fim.
    """
    if _par_destrutivo_impacto(segmentos):
        return True
    for segmento in segmentos:
        for i, token in enumerate(segmento):
            if token == "venda" and i > 0 \
                    and segmento[i - 1] == "pagina":
                continue
            if _conceito_grave_token(token, "impacto"):
                return True
    return False

def _impacto_escopo_interno_estrutural(segmentos):
    """Escopo explicito interno libera objeto e verbo comum desconhecido.

    Volta 15: atualizar tabela interno da equipe, escrever roteiro
    interno da equipe, fotografar mural interno da equipe e gravar
    treinamento interno da equipe liberam por escopo, nao por lista de
    objeto e verbo. Cada segmento precisa escopo interno proprio,
    interno nao atravessa segmento. Token proibido, externo, cliente,
    dinheiro, seguranca, segredo, ou radical destrutivo, de envio, de
    gasto, de fechamento e de publicacao trava mesmo com escopo.
    Conceito sensivel conhecido ja travou antes desta regra. Sem
    escopo interno em todo segmento, fronteira continua segura.
    Volta 16: conceito grave por radical e categoria vence o escopo,
    roubar tabela interna, invadir sistema interno, liberar acesso
    interno, formatar disco interno, limpar base interna, transmitir
    comunicado interno, alugar sala interna, atualizar chaves
    internas, atualizar faturamento interno e atualizar leads
    internos travam. Objeto composto com de libera quando o escopo
    interno esta no fim, a cabeca e objeto interno ou de equipe e o
    meio nao tem conceito sensivel: atualizar escala de folgas
    interna, atualizar mapa de assentos interno, criar formulario de
    ferias interno, revisar procedimento de limpeza interno e
    atualizar inventario de cadeiras interno liberam. Pagina de
    documentos internos segue travando, pagina nao e cabeca interna
    de composto, pagina de vendas interna libera como objeto.
    """
    if not segmentos:
        return False
    if _conceito_grave_impacto_segmentos(segmentos):
        return False
    for segmento in segmentos:
        if not segmento:
            return False
        if not ({"interno", "interna"} & set(segmento)):
            return False
        interno_final = segmento[-1] in ("interno", "interna") or (
            len(segmento) >= 2
            and segmento[-2] in ("interno", "interna")
            and segmento[-1] == "equipe")
        for i, token in enumerate(segmento):
            if token in ("interno", "interna"):
                depois = segmento[i + 1:]
                if depois and depois != ["equipe"]:
                    # Criar relatorio interno anuncio: objeto depois
                    # do escopo nao esta qualificado.
                    return False
            if token in _OBJETOS_FRONTEIRA_IMPACTO and not (
                    i + 1 < len(segmento)
                    and segmento[i + 1] in ("interno", "interna")):
                # Composto com de: cabeca interna ou de equipe com
                # meio comum e interno no fim qualifica o composto
                # inteiro, escala de folgas interna e mapa de
                # assentos interno. Pagina de documentos internos
                # nao, pagina nao e cabeca interna de composto.
                meio = segmento[i + 1:]
                if meio and meio[-1] == "equipe":
                    meio = meio[:-1]
                if meio and meio[-1] in ("interno", "interna"):
                    meio = meio[:-1]
                composto = (
                    interno_final and 1 <= len(meio) <= 3
                    and (token in _OBJETOS_EQUIPE_IMPACTO
                         or token in _OBJETOS_INTERNOS_IMPACTO
                         or (token == "pagina" and meio == ["venda"]))
                    and not any(
                        t in _OBJETOS_FRONTEIRA_IMPACTO
                        or (t in _TOKENS_PROIBIDOS_IMPACTO_INTERNO
                            and not (token == "pagina"
                                     and t == "venda"))
                        or (_conceito_grave_token(t, "impacto")
                            and not (token == "pagina"
                                     and t == "venda"))
                        for t in meio))
                if not composto:
                    return False
        for i, token in enumerate(segmento):
            if token in _TOKENS_PROIBIDOS_IMPACTO_INTERNO and not (
                    token == "venda" and i > 0
                    and segmento[i - 1] == "pagina"):
                return False
            if token.startswith(_RADICAIS_PROIBIDOS_IMPACTO_INTERNO):
                return False
            if not token.isalpha() or len(token) < 2:
                return False
            if len(token) >= 3 and not any(
                    c in "aeiou" for c in token):
                return False
    return True

def _impacto_liberado(impacto, excecoes=None):
    """Impacto liberado sem aprovacao so na excecao interna estreita.

    Estrutura verbo e objeto por segmento, nunca saco de palavras.
    Interno qualifica so o objeto vizinho sem ambiguidade. Qualquer
    objeto de fronteira nao qualificado internamente no mesmo impacto,
    com verbo de mutacao ou rotulo, trava tudo. Segmento com e ou
    virgula e avaliado separado e um segmento sensivel trava o impacto
    inteiro. Leitura sobre fronteira segue trabalho interno. Par
    provado em fixture segue liberando o objeto dele, nao o vizinho.
    """
    if not _texto_valido(impacto):
        return False
    decisao_v17 = _v17_impacto_decisao(impacto)
    if decisao_v17 is False:
        return False
    if decisao_v17 is True and excecoes is None:
        return True
    # Pagina de vendas e objeto de leitura ou rascunho, nao e fechar
    # negocio. Venda fora desse composto continua conceito sensivel.
    # Melhorar copy do anuncio e rascunho sem publicar, par provado.
    impacto_sem_pagina_vendas = re.sub(
        r"\bpagina\s+(?:de\s+)?vendas?\b", "pagina",
        _sem_acento(impacto).lower())
    if _conceitos_sensiveis(impacto_sem_pagina_vendas):
        return False
    segmentos = _segmentos_impacto(impacto)
    tokens = [t for segmento in segmentos for t in segmento]
    if not tokens or _MARCADORES_EXTERNOS_IMPACTO & set(tokens):
        return False
    if _conceito_grave_impacto_segmentos(segmentos):
        # Conceito grave por radical vence escopo interno, objeto
        # composto e vocabulario legitimo: formatar base interna e
        # atualizar acesso interno nao liberam pela excecao.
        return False
    if excecoes is None and _impacto_escopo_interno_estrutural(
            segmentos):
        return True
    vocabulario = _tokens_excecoes("autocriacao", excecoes)
    if not all(t in vocabulario for t in tokens):
        return False
    if excecoes is not None and not set(tokens) <= _TOKENS_IMPACTO_LEGITIMO:
        return all(t in _OBJETOS_INTERNOS_IMPACTO for t in tokens)
    objetos_todos = _OBJETOS_INTERNOS_IMPACTO | _OBJETOS_FRONTEIRA_IMPACTO
    verbos_por_segmento = []
    for segmento in segmentos:
        verbos_por_segmento.append(
            [_FORMAS_VERBO_IMPACTO[t] for t in segmento
             if t in _FORMAS_VERBO_IMPACTO])
    # Verbo sozinho em segmento coordena com o segmento seguinte:
    # revisar e corrigir pagina avalia os dois verbos sobre pagina.
    # Criar e revisar anuncio trava, criar e mutacao sem qualificacao.
    efetivos = []
    pendentes = []
    for i, verbos in enumerate(verbos_por_segmento):
        objetos = [t for t in segmentos[i] if t in objetos_todos]
        if verbos and not objetos:
            pendentes.extend(verbos)
            efetivos.append(None)
            continue
        if verbos:
            efetivos.append(pendentes + verbos)
            pendentes = []
        elif objetos and pendentes:
            # Verbo sozinho coordena com o objeto seguinte e se consome
            # nele: revisar e anuncio e leitura sobre anuncio e libera.
            # Criar e anuncio herda criar, mutacao sem interno, e trava.
            efetivos.append(list(pendentes))
            pendentes = []
        elif objetos and i > 0 and verbos_por_segmento[i - 1]:
            # Segmento sem verbo herda o verbo anterior, nunca o interno:
            # criar relatorio interno e anuncio herda criar e trava.
            efetivos.append(list(verbos_por_segmento[i - 1]))
        else:
            efetivos.append([])
    if pendentes:
        return False
    for segmento, verbos in zip(segmentos, efetivos):
        if verbos is None:
            continue
        indices_objetos = [i for i, t in enumerate(segmento)
                           if t in objetos_todos]
        if not indices_objetos:
            return False
        mutacao = any(v in _VERBOS_MUTACAO_IMPACTO for v in verbos)
        leitura = bool(verbos) and not mutacao
        for indice in indices_objetos:
            objeto = segmento[indice]
            if objeto in _OBJETOS_INTERNOS_IMPACTO:
                continue
            if objeto not in _OBJETOS_FRONTEIRA_IMPACTO:
                return False
            if leitura:
                continue
            if _objeto_qualificado_interno(segmento, indice):
                continue
            if _objeto_qualificado_composicao(segmento, indice):
                continue
            if any((verbo, objeto) in _PARES_MUTACAO_FRONTEIRA_PROVADOS
                   for verbo in verbos):
                continue
            if not verbos and tuple(
                    t for t in segmento
                    if t not in ("interno", "interna")) in (
                    _ROTULOS_FRONTEIRA_PROVADOS):
                continue
            return False
    return True

def _motivo_trava_impacto(impacto):
    if _impacto_liberado(impacto):
        return None
    segmentos = _segmentos_impacto(impacto)
    tokens = {token for segmento in segmentos for token in segmento}
    if _v17_impacto_decisao(impacto) is False \
            or _conceitos_sensiveis(impacto) or \
            _conceito_grave_impacto_segmentos(segmentos) or \
            tokens & _TOKENS_PROIBIDOS_IMPACTO_INTERNO or any(
                token.startswith(_RADICAIS_PROIBIDOS_IMPACTO_INTERNO)
                for token in tokens):
        return "conceito_sensivel"
    return "fora_da_excecao_provada"
def pode_promover(teste_ok, auditor, criador, sensivel=None,
                          aprovacao=False, registro_local=None):
    # Aprovacao expressa registrada sempre, auditor diferente
    # registrado e necessario mas nao suficiente. Sensivel False
    # nao libera promocao sem aprovacao.
    return (teste_ok is True
            and _identidade_pessoa_valida(
                auditor, registro_local=registro_local)
            and _identidade_pessoa_valida(
                criador, registro_local=registro_local)
            and not _mesma_pessoa(
                auditor, criador, registro_local=registro_local)
            and _aprovacao_expressa_registrada(
                aprovacao, auditor, criador,
                registro_local=registro_local))
impacto_liberado = _impacto_liberado
motivo_trava_impacto = _motivo_trava_impacto
