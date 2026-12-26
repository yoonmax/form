#import <Metal/Metal.h>
#include <algorithm>
#include <cmath>
#include <chrono>
#include <cstdio>

float halton(int n,int base) {
    float x=0, f=1;
    while(n>0) {f/=base;x+=f*(n%base);n/=base;}
    return x;
}
int main(int argc,char** argv) {
    @autoreleasepool {
        if(argc<4) {fprintf(stderr,"width samples first-last ...\n");return 2;}
        int width=atoi(argv[1]),height=width*9/16,samples=atoi(argv[2]);
        auto gpu=MTLCreateSystemDefaultDevice();
        auto queue=[gpu newCommandQueue];
        NSError *err=nil;
        auto code=[NSString stringWithContentsOfFile:@"blender/studio.metal" encoding:NSUTF8StringEncoding error:&err];
        auto lib=[gpu newLibraryWithSource:code options:nil error:&err];
        if(!lib){NSLog(@"%@",err);return 1;}
        auto pipeline=[MTLRenderPipelineDescriptor new];
        pipeline.vertexFunction=[lib newFunctionWithName:@"project"];
        pipeline.fragmentFunction=[lib newFunctionWithName:@"surface"];
        pipeline.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;
        pipeline.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
        auto render=[gpu newRenderPipelineStateWithDescriptor:pipeline error:&err];
        auto resolve=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"resolve"] error:&err];
        auto finish=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&err];
        if(!render||!resolve||!finish){NSLog(@"%@",err);return 1;}
        auto desc=[MTLDepthStencilDescriptor new];
        desc.depthCompareFunction=MTLCompareFunctionLess;
        desc.depthWriteEnabled=YES;
        auto tests=[gpu newDepthStencilStateWithDescriptor:desc];
        NSData *geometry=[NSData dataWithContentsOfFile:@"tmp/mesh.bin" options:NSDataReadingMappedIfSafe error:&err];
        NSData *animation=[NSData dataWithContentsOfFile:@"tmp/stage.bin"];
        if(!geometry||animation.length!=2100*1024)return 1;
        auto mesh=[gpu newBufferWithBytes:geometry.bytes length:geometry.length options:MTLResourceStorageModeShared];
        const float *data=(const float*)animation.bytes;
        auto target=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA16Float width:width height:height mipmapped:NO];
        target.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
        target.storageMode=MTLStorageModePrivate;
        auto surface=[gpu newTextureWithDescriptor:target];
        auto sum=[gpu newTextureWithDescriptor:target];
        target.usage=MTLTextureUsageRenderTarget;
        target.pixelFormat=MTLPixelFormatDepth32Float;
        auto zbuffer=[gpu newTextureWithDescriptor:target];
        auto pixels=[gpu newBufferWithLength:width*height*4 options:MTLResourceStorageModeShared];
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        pass.colorAttachments[0].texture=surface;
        pass.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,0);
        pass.colorAttachments[0].loadAction=MTLLoadActionClear;
        pass.colorAttachments[0].storeAction=MTLStoreActionStore;
        pass.depthAttachment.texture=zbuffer;
        pass.depthAttachment.loadAction=MTLLoadActionClear;
        pass.depthAttachment.storeAction=MTLStoreActionDontCare;
        auto start=std::chrono::steady_clock::now();
        for(int arg=3;arg<argc;arg++){
            int first,last;
            if(sscanf(argv[arg],"%d-%d",&first,&last)==1)last=first;
            for(int frame=first;frame<=last;frame++) @autoreleasepool {
                id<MTLCommandBuffer> cmd=[queue commandBuffer];
                auto grid=MTLSizeMake(width,height,1),group=MTLSizeMake(16,16,1);
                for(int i=0;i<samples;i++){
                    const float *state=data+(frame-1)*256;
                    float stage[256];
                    float dt=((i+.5f)/samples-.5f)*state[19];
                    int off=dt>0?256:-256;
                    if((frame==1&&dt<0)||(frame==2100&&dt>0)||state[19]<.01)dt=0,off=0;
                    for(int j=0;j<256;j++)stage[j]=state[j]+fabsf(dt)*(state[j+off]-state[j]);
                    float a=2.39996323*i,b=stage[18]*sqrtf((i+.5f)/samples);
                    stage[236]=cosf(a)*b;stage[237]=sinf(a)*b;
                    stage[238]=(halton(i+1,2)-.5f)/width;stage[239]=(halton(i+1,3)-.5f)/width;
                    stage[240]=i;
                    auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
                    [enc setRenderPipelineState:render];[enc setDepthStencilState:tests];
                    [enc setVertexBuffer:mesh offset:0 atIndex:0];
                    [enc setVertexBytes:stage length:sizeof(stage) atIndex:1];
                    [enc setFragmentBytes:stage length:sizeof(stage) atIndex:1];
                    [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:mesh.length/64];
                    [enc endEncoding];
                    auto ao=[cmd computeCommandEncoder];[ao setComputePipelineState:resolve];
                    [ao setTexture:surface atIndex:0];[ao setTexture:sum atIndex:1];
                    [ao setBytes:stage length:sizeof(stage) atIndex:0];
                    [ao dispatchThreads:grid threadsPerThreadgroup:group];[ao endEncoding];
                }
                float count=samples;
                auto tone=[cmd computeCommandEncoder];[tone setComputePipelineState:finish];
                [tone setTexture:sum atIndex:0];[tone setBuffer:pixels offset:0 atIndex:0];
                [tone setBytes:&count length:sizeof(count) atIndex:1];
                [tone dispatchThreads:grid threadsPerThreadgroup:group];[tone endEncoding];
                [cmd commit];[cmd waitUntilCompleted];
                if(cmd.error){NSLog(@"%@",cmd.error);return 1;}
                if(fwrite(pixels.contents,1,pixels.length,stdout)!=pixels.length)return 1;
                fprintf(stderr,"%d %.3fs\n",frame,std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
            }
        }
    }
}
