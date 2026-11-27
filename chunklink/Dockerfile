# Verificação independente da suíte (pedido do parecer da DSM2): não exige .NET instalado.
#   docker build -t chunklink .            # compila e roda os testes durante o build
#   docker run --rm chunklink depurar      # executa o cenário controlado
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
# ImageSharp 3.2 exige chave de licença (gratuita para uso acadêmico, "community") só em builds Release.
#   docker build --build-arg CONFIG=Release --build-arg SIXLABORS_LICENSE_KEY=<chave> .
ARG CONFIG=Debug
ARG SIXLABORS_LICENSE_KEY=""
WORKDIR /src
COPY . .
RUN test -d tcc-vendor || (echo "tcc-vendor/ ausente: use o zip da entrega ou rode ferramentas/empacotar.sh" && exit 1)
RUN dotnet build ChunkLink.sln -c $CONFIG -nologo "-p:SixLaborsLicenseKey=$SIXLABORS_LICENSE_KEY" \
 && dotnet test ChunkLink.sln -c $CONFIG --no-build -nologo --logger "console;verbosity=normal"
RUN dotnet publish src/ChunkLink.Cli -c $CONFIG -o /app --no-build -nologo

FROM mcr.microsoft.com/dotnet/runtime:8.0
WORKDIR /app
COPY --from=build /app .
COPY --from=build /src/dados /app/dados
ENTRYPOINT ["dotnet", "chunklink.dll"]
CMD ["depurar"]
