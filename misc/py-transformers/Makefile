PORTNAME=	transformers
DISTVERSION=	4.45.2
CATEGORIES=	misc python
MASTER_SITES=	https://files.pythonhosted.org/packages/4b/4c/3862b2dd6cdf83b187897bd351da0f7fb74d0df642b03c6f5d06353a3ca0/
DISTNAME=	transformers-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Transformer-based machine learning for text, computer vision and audio
WWW=		https://huggingface.co/transformers

LICENSE=	APACHE20
LICENSE_FILE=	${WRKSRC}/LICENSE

# The main-tree port (5.3.0) unconditionally pulls the full torch stack,
# torchvision, torchaudio, librosa and sagemaker. Frigate only uses the core
# package (AutoTokenizer / AutoFeatureExtractor for embeddings), so this
# overlay builds 4.45 with the core dependencies only.
USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}filelock>0:sysutils/py-filelock@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}huggingface-hub>0:misc/py-huggingface-hub@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}numpy>0:math/py-numpy@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}packaging>0:devel/py-packaging@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pyyaml>0:devel/py-pyyaml@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}regex>0:textproc/py-regex@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}requests>0:www/py-requests@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}safetensors>0:misc/py-safetensors@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}tokenizers>0:textproc/py-tokenizers@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}tqdm>0:misc/py-tqdm@${PY_FLAVOR}

CHECKSUM=	sha256 72bc390f6b203892561f05f86bbfaa0e234aab8e927a83e62b9d92ea7e3ae101

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/src/transformers && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/transformers

post-install:
	${REINPLACE_CMD} \
		-e 's/tokenizers>=0.20,<0.21/tokenizers>=0.20/' \
		-e 's/huggingface-hub>=0.23.2,<1.0/huggingface-hub>=0.23.2/' \
		${STAGEDIR}${PYTHON_SITELIBDIR}/transformers/dependency_versions_table.py
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
