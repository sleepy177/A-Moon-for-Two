#include "DawnWaves.h"
#include "Engine/TextureRenderTarget2D.h"
#include "TextureResource.h"
#include "GlobalShader.h"
#include "RenderGraphUtils.h"
#include "RenderGraphBuilder.h"
#include "ShaderParameterStruct.h"
#include "Modules/ModuleManager.h"
#include "RenderTargetPool.h"
#include "RHICommandList.h"
IMPLEMENT_MODULE(FDefaultModuleImpl,DawnWaves)
class FDawnCS : public FGlobalShader
{
    DECLARE_GLOBAL_SHADER(FDawnCS);
    SHADER_USE_PARAMETER_STRUCT(FDawnCS,FGlobalShader);
    BEGIN_SHADER_PARAMETER_STRUCT(FParameters,)
        SHADER_PARAMETER_RDG_TEXTURE(Texture2D,Prev)
        SHADER_PARAMETER_RDG_TEXTURE_UAV(RWTexture2D<float4>,Next)
        SHADER_PARAMETER_RDG_BUFFER_SRV(StructuredBuffer<uint>,Depth)
        SHADER_PARAMETER(FVector4f,A)
        SHADER_PARAMETER(FVector4f,B)
        SHADER_PARAMETER(FVector4f,Boat)
        SHADER_PARAMETER(FVector4f,Heading)
        SHADER_PARAMETER(FVector4f,Zones)
    END_SHADER_PARAMETER_STRUCT()
    static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P)
    {return IsFeatureLevelSupported(P.Platform,ERHIFeatureLevel::SM5);}
};
IMPLEMENT_GLOBAL_SHADER(FDawnCS,"/Project/Wave.usf","MainCS",SF_Compute);
void StepDawn(FTextureRenderTargetResource* Front,FTextureRenderTargetResource* Back,FWaveInputs Input)
{
    ENQUEUE_RENDER_COMMAND(DawnWaveStep)([Front,Back,Input](FRHICommandListImmediate& Cmd){
        FRDGBuilder G(Cmd);
        auto* Read=G.RegisterExternalTexture(CreateRenderTarget(Front->GetRenderTargetTexture(),TEXT("DawnRead")));
        auto* Write=G.RegisterExternalTexture(CreateRenderTarget(Back->GetRenderTargetTexture(),TEXT("DawnWrite")));
        if(Input.Reset) AddClearUAVPass(G,G.CreateUAV(Read),FVector4f(0,0,0,0));
        static const uint32 Bytes[]={
#include "BakedDepth.inl"
        };
        auto* Data=CreateStructuredBuffer(G,TEXT("Depth"),sizeof(uint32),UE_ARRAY_COUNT(Bytes),Bytes,sizeof(Bytes));
        TShaderMapRef<FDawnCS> Shader(GetGlobalShaderMap(GMaxRHIFeatureLevel));
        for(int i=0;i<Input.Steps;++i){
            auto* P=G.AllocParameters<FDawnCS::FParameters>();
            P->Prev=Read;P->Next=G.CreateUAV(Write);P->Depth=G.CreateSRV(Data);
            P->A=Input.A;P->B=Input.B;P->Boat=Input.Boat;P->Heading=Input.Heading;P->Zones=Input.Zones;
            FComputeShaderUtils::AddPass(G,RDG_EVENT_NAME("Dawn90"),Shader,P,FIntVector(16,128,1));
            Swap(Read,Write);
        }
        G.SetTextureAccessFinal(Read,ERHIAccess::SRVMask);
        G.Execute();
    });
}
